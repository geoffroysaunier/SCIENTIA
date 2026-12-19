import json
import sys
import tempfile
import time
import unicodedata
from pathlib import Path

from scientia.chat.answers import answer_question
from scientia.chat.generation import get_generation_backend
from scientia.core.config import default_config
from scientia.core.permissions import create_permissions
from scientia.search.rerank import get_reranker


def normalize(text: str) -> str:
    text = text.lower().replace("−", "-").replace("∆", "δ")
    decomposed = unicodedata.normalize("NFD", text)
    stripped = "".join(c for c in decomposed if not unicodedata.combining(c))

    return "".join(stripped.split())


def answer_body(text: str) -> str:
    if text.startswith("Réponse") and " : " in text:
        return text.split(" : ", 1)[1]

    return text


def judge(text: str, case: dict) -> tuple[list[list[str]], list[str]]:
    haystack = normalize(text)
    missing = [
        group
        for group in case["required"]
        if not any(normalize(term) in haystack for term in group)
    ]
    forbidden = [
        term for term in case.get("forbidden", []) if normalize(term) in haystack
    ]

    return missing, forbidden


def main(path: str = "eval/generation.json") -> None:
    cases = json.loads(Path(path).read_text(encoding="utf-8"))
    config = default_config()
    permissions = create_permissions(
        "chat:answer", "chat:generate", "ingest:search", "ingest:embed"
    )
    generation = get_generation_backend(config)
    reranker = get_reranker(config)

    if generation is None:
        print("Aucun modèle de génération disponible")
        return

    if reranker is not None:
        reranker.close = lambda: None

    passed = 0
    refusals = 0
    covered = 0
    total_groups = 0
    elapsed_total = 0.0
    records = []

    for index, case in enumerate(cases, 1):
        start = time.perf_counter()
        answer = answer_question(
            case["question"],
            config=config,
            permissions=permissions,
            generation=generation,
            reranker=reranker,
        )
        elapsed = time.perf_counter() - start
        body = answer_body(answer.text)
        missing, forbidden = judge(body, case)
        refused = "informationnonverifiable" in normalize(body)
        ok = not refused and not missing and not forbidden
        status = "OK" if ok else "RF" if refused else "KO"
        refusals += refused
        passed += ok
        covered += len(case["required"]) - len(missing)
        total_groups += len(case["required"])
        elapsed_total += elapsed
        records.append({"question": case["question"], "ok": ok, "answer": body})

        print(f"{index:2d} {status} {elapsed:5.1f} s {case['question']}")

        if missing:
            print("      manque :", " | ".join("/".join(group) for group in missing))

        if forbidden:
            print("      interdit :", ", ".join(forbidden))

    print(
        f"{generation.name} : {passed}/{len(cases)} cas, {refusals} refus, "
        f"groupes {covered}/{total_groups}, "
        f"{elapsed_total / len(cases):.1f} s par question"
    )
    target = Path(tempfile.gettempdir()) / f"generation_{generation.name}.json"
    target.write_text(
        json.dumps(records, ensure_ascii=False, indent=1), encoding="utf-8"
    )
    print(f"Réponses enregistrées : {target}")


if __name__ == "__main__":
    main(*sys.argv[1:2])
