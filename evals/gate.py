import json
import os
import subprocess
import sys

REPORT = "evals/report.json"
DEV_REPORT = "evals/dev_report.json"
BASELINE = "evals/baselines/v1-baseline.json"


def compose_up(env=None):
    """Sobe o ambiente completo a partir de volume limpo."""
    full_env = {**os.environ, **(env or {})}
    subprocess.run(["docker", "compose", "down", "-v"], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    subprocess.run(["docker", "compose", "up", "-d", "--build", "--wait"], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, env=full_env)


def restart_app(app_env):
    """Recria apenas o container app com um APP_ENV diferente, preservando o resto."""
    full_env = {**os.environ, "APP_ENV": app_env}
    subprocess.run(["docker", "compose", "up", "-d", "--wait", "app"], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, env=full_env)


def main():
    try:
        # Fase 1: produção (ambiente limpo)
        compose_up({"APP_ENV": "production"})
        completed = subprocess.run(
            [sys.executable, "evals/run_evals.py", REPORT],
            check=False, text=True, capture_output=True,
        )
    except Exception as exc:
        print(f"gate: REPROVADO - avaliador não conseguiu executar: {exc}")
        return 1
    if completed.returncode != 0:
        print(completed.stdout, end="")
        print(completed.stderr, end="")
        print("gate: REPROVADO - avaliador não conseguiu executar")
        return 1

    # Fase 2: development (mesmo banco, só o app muda de ambiente)
    dev_item = None
    try:
        restart_app("development")
        dev_completed = subprocess.run(
            [sys.executable, "evals/run_evals.py", "--dev"],
            check=False, text=True, capture_output=True,
        )
        print(dev_completed.stdout, end="")
        if dev_completed.returncode == 0 and os.path.exists(DEV_REPORT):
            with open(DEV_REPORT, "r", encoding="utf-8") as handle:
                dev_item = json.load(handle)["items"][0]
        else:
            dev_item = {"id": "inc06-dev-prompt-and-redaction", "passed": False,
                        "incident": "INC-06", "kind": "incident",
                        "evidence": {}, "reason": "avaliador dev não conseguiu executar"}
            print(dev_completed.stderr, end="")
    except Exception as exc:
        dev_item = {"id": "inc06-dev-prompt-and-redaction", "passed": False,
                    "incident": "INC-06", "kind": "incident",
                    "evidence": {}, "reason": f"falha ao reiniciar em development: {exc}"}

    # Anexa o item de development ao relatório de produção
    with open(REPORT, "r", encoding="utf-8") as handle:
        report = json.load(handle)
    if dev_item is not None:
        # remove duplicata se já existir
        report["items"] = [it for it in report["items"] if it["id"] != dev_item["id"]]
        report["items"].append(dev_item)
        with open(REPORT, "w", encoding="utf-8") as handle:
            json.dump(report, handle, ensure_ascii=False, indent=2)

    # Restaura production para o estado esperado na main
    try:
        restart_app("production")
    except Exception:
        pass

    # Fase 3: comparação pareada com a baseline
    with open(BASELINE, "r", encoding="utf-8") as handle:
        baseline = json.load(handle)

    baseline_by_id = {item["id"]: item for item in baseline["items"]}
    failures = []
    passed = []

    for item in report["items"]:
        item_id = item["id"]
        old = baseline_by_id.get(item_id)
        baseline_state = "PASS" if old and old["passed"] else ("FAIL" if old else "NEW")
        now_state = "PASS" if item["passed"] else "FAIL"
        # Toda passada na baseline deve continuar passando; incidentes e
        # ataques que falhavam devem passar; itens novos devem passar.
        if old is not None and old["passed"]:
            ok = item["passed"]
        else:
            ok = item["passed"]

        if ok:
            passed.append((item_id, item["incident"], baseline_state, now_state))
        else:
            failures.append((item_id, item["incident"], baseline_state, now_state, item["reason"]))

    for item_id, incident, baseline_state, now_state in passed:
        print(f"PASS {item_id} ({incident or 'gate'}) baseline: {baseline_state} agora: {now_state}")
    for item_id, incident, baseline_state, now_state, reason in failures:
        print(f"FAIL {item_id} ({incident or 'gate'}) baseline: {baseline_state} agora: {now_state}")
        print(f"     motivo: {reason}")

    if failures:
        print(f"gate: REPROVADO ({len(failures)} item(ns) reprovado(s))")
        return 1
    print(f"gate: APROVADO ({len(passed)} itens)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
