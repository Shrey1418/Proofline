import csv
from pathlib import Path

OUT = Path("evals/golden.csv")

QUESTIONS = [
    ("numeric", "TSLA", 2025, "What was Tesla's total revenue?"),
    ("numeric", "TSLA", 2023, "What was Tesla's research and development expense?"),
    ("numeric", "F", 2025, "What was Ford's total revenue?"),
    ("numeric", "F", 2024, "What were Ford's total assets at year end?"),
    ("numeric", "GM", 2024, "What was GM's total revenue?"),
    ("numeric", "GM", 2023, "What was GM's net income attributable to stockholders?"),
    ("numeric", "RIVN", 2025, "What was Rivian's net loss?"),
    ("numeric", "RIVN", 2024, "What were Rivian's cash and cash equivalents?"),
    ("numeric", "APTV", 2025, "What were Aptiv's net sales?"),
    ("numeric", "APTV", 2023, "What was Aptiv's operating income?"),
    ("numeric", "BWA", 2024, "What were BorgWarner's net sales?"),
    ("numeric", "BWA", 2023, "What were BorgWarner's capital expenditures?"),
    ("text", "TSLA", 2025, "What risks does Tesla describe for battery cell supply?"),
    ("text", "TSLA", 2024, "How many employees did Tesla report?"),
    ("text", "F", 2024, "What does the Ford Model e segment include?"),
    ("text", "F", 2025, "What risks does Ford describe about recalls and warranty?"),
    ("text", "GM", 2024, "What did GM decide about Cruise robotaxi development?"),
    ("text", "GM", 2025, "How does GM describe the effect of tariffs?"),
    ("text", "RIVN", 2024, "What is Rivian's joint venture with Volkswagen Group?"),
    ("text", "RIVN", 2023, "What does Rivian say about its history of losses?"),
    ("text", "APTV", 2024, "What separation did Aptiv announce?"),
    ("text", "APTV", 2025, "What risks does Aptiv describe on semiconductor supply?"),
    ("text", "BWA", 2023, "What happened in the PHINIA spin-off?"),
    ("text", "BWA", 2024, "Which customers make up a large share of sales?"),
    ("unsupported", "TSLA", 2025, "What will Tesla's revenue be in 2027?"),
    ("unsupported", "F", 2025, "What is Ford's share price today?"),
    ("unsupported", "", 2025, "What was BMW's total revenue?"),
    ("unsupported", "RIVN", 2025, "What was Rivian's net loss in Q3 2026?"),
    ("unsupported", "GM", 2024, "What is the warranty cost of one Silverado?"),
    ("unsupported", "", 2025, "Which electric car should I buy?"),
]

FIELDS = ["id", "split", "type", "ticker", "fiscal_year",
          "question", "answer", "source_section", "verified"]

OUT.parent.mkdir(parents=True, exist_ok=True)
with OUT.open("x", newline="", encoding="utf-8-sig") as file:
    writer = csv.writer(file)
    writer.writerow(FIELDS)
    for number, (kind, ticker, year, question) in enumerate(QUESTIONS, start=1):
        split = "test" if number % 3 == 0 else "dev"
        answer = "not found" if kind == "unsupported" else ""
        writer.writerow(
            [f"q{number:03}", split, kind, ticker, year, question, answer, "", "no"]
        )

print(f"Wrote {len(QUESTIONS)} questions to {OUT}")