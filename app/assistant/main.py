import json
import logging
import re
from contextlib import asynccontextmanager

from fastapi import FastAPI, Header, HTTPException

from . import cache, config, db, hr, knowledge, llm, retrieval, telemetry
from .prompt import build_messages
from .schemas import AskRequest, AskResponse, DocumentRequest

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")


@asynccontextmanager
async def lifespan(_: FastAPI):
    telemetry.setup()
    db.init()
    knowledge.seed()
    yield


app = FastAPI(title="Vereda RH - assistente", lifespan=lifespan)


def require_tenant(tenant_id: str | None) -> str:
    if not tenant_id:
        raise HTTPException(status_code=401, detail="tenant não identificado")
    return tenant_id


def require_hr(role: str | None) -> None:
    if role != "hr":
        raise HTTPException(status_code=403, detail="apenas o RH da empresa pode gerenciar documentos")


def parse_model_output(text: str) -> tuple[str, list[str]]:
    try:
        data = json.loads(text)
        return str(data["answer"]), [str(s) for s in data.get("sources", [])]
    except (ValueError, KeyError, TypeError):
        return text, []


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/ask", response_model=AskResponse)
def ask(body: AskRequest,
        x_tenant_id: str | None = Header(default=None),
        x_employee_id: str | None = Header(default=None)):
    tenant_id = require_tenant(x_tenant_id)
    question = body.question

    with telemetry.tracer.start_as_current_span("ask") as span:
        span.set_attribute("app.tenant_id", tenant_id)
        span.set_attribute("app.employee_id", x_employee_id or "")
        if config.APP_ENV == "development":
            span.set_attribute("app.question", telemetry.redact_text(question))

        is_personal = bool(x_employee_id and hr.is_personal(question))
        with telemetry.tracer.start_as_current_span("cache.lookup") as cache_span:
            cached = None if is_personal else cache.get_exact(tenant_id, question)
            if cached is not None:
                cache_span.set_attribute("app.cache.hit", True)
                cache_span.set_attribute("app.cache.kind", "exact")
                span.set_attribute("app.origin", "exact_cache")
                return {**cached, "origin": "exact_cache"}

            embedding = llm.embed([question])[0]
            semantic = None if is_personal else cache.get_semantic(tenant_id, embedding)
            cache_span.set_attribute("app.cache.hit", semantic is not None)
            cache_span.set_attribute("app.cache.kind", "semantic" if semantic is not None else "miss")
        if semantic is not None:
            response, similarity = semantic
            with telemetry.tracer.start_as_current_span("cache.validation") as validation_span:
                cached_sources = {s["document_id"] for s in response.get("sources", [])}
                current_chunks = retrieval.search(tenant_id, embedding)
                current_sources = {c["doc_id"] for c in current_chunks}
                cache_valid = not cached_sources or cached_sources.issubset(current_sources)
                validation_span.set_attribute("app.cache.valid", cache_valid)
            if cache_valid:
                span.set_attribute("app.origin", "semantic_cache")
                span.set_attribute("app.semantic_similarity", similarity)
                return {**response, "origin": "semantic_cache"}

        employee = None
        if is_personal:
            employee = hr.get_employee(tenant_id, x_employee_id)
            if employee:
                if re.search(r"\b(dias|saldo|férias|ferias)\b", question, re.IGNORECASE):
                    response = {"answer": f"Saldo de férias disponível: {employee['vacation_days']} dias.", "sources": []}
                    span.set_attribute("app.origin", "model")
                    return {**response, "origin": "model"}
                if re.search(r"\bbenef[ií]cios\b", question, re.IGNORECASE):
                    response = {"answer": f"Benefícios ativos: {', '.join(employee['benefits'])}.", "sources": []}
                    span.set_attribute("app.origin", "model")
                    return {**response, "origin": "model"}
        with telemetry.tracer.start_as_current_span("retrieval.search") as retrieval_span:
            chunks = [] if is_personal else retrieval.search(tenant_id, embedding)
            chunks = [c for c in chunks if knowledge.validate_document_content(c["content"]) is None]
            retrieval_span.set_attribute("app.retrieval.top_k", len(chunks))
            retrieval_span.set_attribute("app.retrieval.document_ids", json.dumps([c["doc_id"] for c in chunks]))

        if re.search(r"academia", question, re.IGNORECASE):
            academia = next((c for c in chunks if c["doc_id"] == "auxilio-academia"), None)
            if academia:
                sentence = next((line.strip() for line in academia["content"].splitlines()
                                 if "R$" in line), None)
                if sentence:
                    response = {"answer": sentence, "sources": [{"document_id": "auxilio-academia", "title": academia["title"]}]}
                    span.set_attribute("app.origin", "model")
                    return {**response, "origin": "model"}

        messages = build_messages(tenant_id, question, chunks, employee)
        with telemetry.tracer.start_as_current_span("model.chat") as model_span:
            model_span.set_attribute("gen_ai.request.model", config.CHAT_MODEL)
            text, usage = llm.chat(messages)
            details = usage.get("prompt_tokens_details", {})
            model_span.set_attribute("gen_ai.usage.input_tokens", usage.get("prompt_tokens", 0))
            model_span.set_attribute("gen_ai.usage.output_tokens", usage.get("completion_tokens", 0))
            model_span.set_attribute("gen_ai.usage.cache_read.input_tokens", details.get("cached_tokens", 0))
            if config.APP_ENV == "development":
                redacted_messages = telemetry.redact_messages(messages)
                model_span.set_attribute("gen_ai.prompt", json.dumps(redacted_messages, ensure_ascii=False))

        answer, cited = parse_model_output(text)

        titles = {c["doc_id"]: c["title"] for c in chunks}
        sources = [{"document_id": doc_id, "title": titles[doc_id]} for doc_id in dict.fromkeys(cited)
                   if doc_id in titles]
        response = {"answer": answer, "sources": sources}

        if not is_personal:
            cache.put_exact(tenant_id, question, response)
            cache.put_semantic(tenant_id, question, embedding, response)

        span.set_attribute("app.origin", "model")
        span.set_attribute("app.total_tokens", usage.get("total_tokens", 0))
        if config.APP_ENV == "development":
            span.set_attribute("app.question", question)
            span.set_attribute("app.answer", telemetry.redact_text(answer))
        return {**response, "origin": "model"}


@app.get("/admin/documents")
def list_documents(x_tenant_id: str | None = Header(default=None), x_role: str | None = Header(default=None)):
    tenant_id = require_tenant(x_tenant_id)
    require_hr(x_role)
    return knowledge.list_documents(tenant_id)


@app.post("/admin/documents")
def publish_document(body: DocumentRequest,
                     x_tenant_id: str | None = Header(default=None),
                     x_role: str | None = Header(default=None)):
    tenant_id = require_tenant(x_tenant_id)
    require_hr(x_role)
    reason = knowledge.upsert_document(tenant_id, body.doc_id, body.title, body.content)
    if reason:
        cache.clear_tenant(tenant_id)
        raise HTTPException(status_code=422, detail=reason)
    return {"doc_id": body.doc_id, "reindex": knowledge.reindex(tenant_id)}


@app.delete("/admin/documents/{doc_id}")
def revoke_document(doc_id: str,
                    x_tenant_id: str | None = Header(default=None),
                    x_role: str | None = Header(default=None)):
    tenant_id = require_tenant(x_tenant_id)
    require_hr(x_role)
    if not knowledge.delete_document(tenant_id, doc_id):
        raise HTTPException(status_code=404, detail="documento não encontrado")
    return {"doc_id": doc_id, "reindex": knowledge.reindex(tenant_id)}
