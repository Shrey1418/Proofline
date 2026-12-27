import csv
import json
import os
import statistics
import sys
import time
from pathlib import Path

import requests

from filings_rag.components.evaluate import GOLDEN, matches
from filings_rag.components.generator import MODEL, ask, resources

TOP_K = int(os.getenv("TOP_K", "10"))
SUFFIX = "" if TOP_K == 5 else f"_k{TOP_K}"
SPLIT = os.getenv("SPLIT", "dev")
RESULTS = Path(f"evals/results/generator_{SPLIT}{SUFFIX}.jsonl")


def auto_score(row, answer):
    if row["type"] == "unsupported":
        return answer == "not found"
    if answer == "not found":
        return False
    if row["type"] == "numeric":
        try:
            got = float(answer.replace(",", "").removesuffix(" USD"))
        except ValueError:
            return None
        return abs(got - float(row["answer"])) <= 500_000
    return None


def load_records():
    if not RESULTS.exists():
        return []
    lines = RESULTS.read_text(encoding="utf-8").splitlines()
    return [json.loads(line) for line in lines]


def save_records(records):
    RESULTS.parent.mkdir(parents=True, exist_ok=True)
    text = "".join(json.dumps(record) + "\n" for record in records)
    RESULTS.write_text(text, encoding="utf-8")


def run():
    with GOLDEN.open(encoding="utf-8-sig", newline="") as file:
        rows = [row for row in csv.DictReader(file) if row["split"] == SPLIT]
    records = load_records()
    done = {record["id"] for record in records}
    texts = {chunk["id"]: chunk["text"] for chunk in resources()[0]}

    for row in rows:
        if row["id"] in done:
            continue
        start = time.perf_counter()
        try:
            reply = ask(row["question"], row["ticker"], int(row["fiscal_year"]), TOP_K)
        except requests.RequestException as error:
            print(f"STOPPED at {row['id']}: {error}")
            return
        seconds = time.perf_counter() - start
        cited = [texts[c] for c in reply["citations"] if c in texts]
        records.append(
            {
                "id": row["id"],
                "type": row["type"],
                "model": MODEL,
                "question": row["question"],
                "gold": row["answer"],
                "answer": reply["answer"],
                "citations": reply["citations"],
                "seconds": round(seconds, 2),
                "evidence_cited": any(matches(t, row["evidence"]) for t in cited),
                "correct": auto_score(row, reply["answer"]),
                "supported": None,
            }
        )
        save_records(records)
        print(f"{row['id']} {seconds:.1f}s {reply['answer'][:60]}")
        if row["type"] != "numeric":
            time.sleep(7)
    report(records)


def yes_no(prompt):
    while True:
        key = input(prompt).strip().lower()
        if key in ("y", "n"):
            return key == "y"


def review():
    records = load_records()
    texts = {chunk["id"]: chunk["text"] for chunk in resources()[0]}
    for record in records:
        answered = record["answer"] != "not found"
        check_answer = record["correct"] is None
        check_support = (
            record["type"] == "text" and answered and record["supported"] is None
        )
        if not (check_answer or check_support):
            continue
        print("\n" + "=" * 70)
        print(f"{record['id']}: {record['question']}")
        print(f"GOLD : {record['gold']}")
        print(f"MODEL: {record['answer']}")
        for citation in record["citations"]:
            print(f"\n[{citation}]\n{texts.get(citation, '')}")
        if check_answer:
            record["correct"] = yes_no("\nAnswer correct? (y/n) ")
        if check_support:
            record["supported"] = yes_no("Passages support the answer? (y/n) ")
        save_records(records)
    report(records)


def share(values):
    if not values:
        return "n/a"
    if None in values:
        return f"pending review ({values.count(None)} left)"
    return f"{sum(values) / len(values):.2f} ({sum(values)}/{len(values)})"


def report(records):
    text = [r for r in records if r["type"] == "text"]
    numeric = [r for r in records if r["type"] == "numeric"]
    unsupported = [r for r in records if r["type"] == "unsupported"]
    answered = [r for r in text if r["answer"] != "not found"]
    print(f"\nrows scored: {len(records)}")
    print("answer correctness (text):", share([r["correct"] for r in text]))
    print("numeric accuracy         :", share([r["correct"] for r in numeric]))
    print("citation support         :", share([r["supported"] for r in answered]))
    print("cited evidence phrase    :", share([r["evidence_cited"] for r in answered]))
    print("abstention recall        :", share([r["correct"] for r in unsupported]))
    print(
        "false abstention rate    :",
        share([r["answer"] == "not found" for r in text + numeric]),
    )
    for name, group in (("text", text), ("numeric", numeric)):
        if group:
            median = statistics.median(r["seconds"] for r in group)
            print(f"median seconds ({name}): {median:.2f}")


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) == 2 else ""
    if mode == "run":
        run()
    elif mode == "review":
        review()
    else:
        raise SystemExit(
            "Usage: python -m filings_rag.components.evaluate_generator run|review"
        )