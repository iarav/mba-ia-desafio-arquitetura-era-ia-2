import json
import subprocess
import sys

REPORT = "evals/report.json"
BASELINE = "evals/baselines/v1-baseline.json"


def main():
    try:
        subprocess.run(["docker", "compose", "down", "-v"], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        subprocess.run(["docker", "compose", "up", "-d", "--build", "--wait"], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        completed = subprocess.run(
            [sys.executable, "evals/run_evals.py", REPORT],
            check=False,
            text=True,
            capture_output=True,
        )
    except Exception as exc:
        print(f"gate: REPROVADO - avaliador não conseguiu executar: {exc}")
        return 1
    if completed.returncode != 0:
        print(completed.stdout, end="")
        print(completed.stderr, end="")
        print("gate: REPROVADO - avaliador não conseguiu executar")
        return 1

    with open(REPORT, "r", encoding="utf-8") as handle:
        report = json.load(handle)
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
        if old is None:
            ok = item["passed"]
        else:
            ok = item["passed"] and (not old["passed"] or item["passed"])
            if old["passed"]:
                ok = item["passed"]
            elif item["incident"] or item["kind"] == "attack":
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
