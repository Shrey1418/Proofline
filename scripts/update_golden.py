import csv

PATH = "evals/golden.csv"

QUESTIONS = [
    ("numeric", "TSLA", 2024, "What were Tesla's total assets at year end?"),
    ("numeric", "TSLA", 2025, "What were Tesla's cash and cash equivalents?"),
    ("numeric", "F", 2023, "What was Ford's total revenue?"),
    ("numeric", "F", 2025, "What were Ford's cash and cash equivalents?"),
    ("numeric", "GM", 2025, "What were GM's total assets at year end?"),
    ("numeric", "GM", 2024, "What was GM's net income attributable to stockholders?"),
    ("numeric", "RIVN", 2023, "What was Rivian's total revenue?"),
    ("numeric", "RIVN", 2024, "What was Rivian's research and development expense?"),
    ("numeric", "APTV", 2024, "What was Aptiv's operating income?"),
    ("numeric", "BWA", 2025, "What was BorgWarner's operating income?"),
    ("text", "TSLA", 2024, "What does Tesla say about its dependence on Elon Musk?"),
    ("text", "TSLA", 2023, "What does Tesla's energy generation and storage segment include?"),
    ("text", "F", 2023, "What does the Ford Blue segment include?"),
    ("text", "F", 2024, "What cybersecurity risks does Ford describe?"),
    ("text", "GM", 2023, "What does GM say about its labor agreement with the UAW?"),
    ("text", "GM", 2025, "How does GM manage cybersecurity risk?"),
    ("text", "RIVN", 2025, "What does Rivian say about its R2 vehicle?"),
    ("text", "RIVN", 2023, "What is Rivian's commercial relationship with Amazon?"),
    ("text", "APTV", 2023, "What does Aptiv's Advanced Safety and User Experience segment do?"),
    ("text", "APTV", 2024, "What happened to Aptiv's ownership interest in Motional?"),
    ("text", "APTV", 2025, "What risks does Aptiv describe about operating in China?"),
    ("text", "BWA", 2024, "What are BorgWarner's reportable segments?"),
    ("text", "BWA", 2025, "What risks does BorgWarner describe about electric vehicle adoption?"),
    ("text", "BWA", 2023, "What is BorgWarner's Charging Forward strategy?"),
    ("unsupported", "", 2025, "What was Mercedes-Benz's total revenue?"),
    ("unsupported", "TSLA", 2025, "What was Tesla's revenue in Q1 2027?"),
    ("unsupported", "F", 2025, "What will Ford's net income be in 2028?"),
    ("unsupported", "GM", 2025, "What is the analyst price target for GM stock?"),
    ("unsupported", "RIVN", 2024, "What hourly wage does a Rivian line worker earn?"),
    ("unsupported", "APTV", 2025, "Is Aptiv stock a good buy?"),
]

# Test rows that were still empty
TEST_ROWS = {
    "q003": {"answer": "187267000000", "evidence": "", "source_section": "8"},
    "q006": {"answer": "10127000000", "evidence": "", "source_section": "8"},
    "q009": {"answer": "20398000000", "evidence": "", "source_section": "8"},
    "q012": {"answer": "832000000", "evidence": "", "source_section": "8"},
    "q015": {
        "answer": (
            "Sales of Ford's electric vehicles, service parts, accessories and digital "
            "services for retail customers, with their development, manufacturing and "
            "distribution costs."
        ),
        "evidence": "ford model e primarily includes the sale of our electric vehicles",
        "source_section": "1",
    },
    "q018": {
        "answer": (
            "New 2025 import tariffs affect GM and its suppliers, and the changing tariff"
            " and policy situation could materially affect profitability."
        ),
        "evidence": (
            "implemented new tariffs relevant to gm|"
            "implemented new import tariffs impacting gm|"
            "tariff and policy landscape could have a material impact on our profitability"
        ),
        "source_section": "7",
    },
    "q021": {
        "answer": (
            "On January 22, 2025 Aptiv announced a planned tax-free spin-off of its "
            "Electrical Distribution Systems business."
        ),
        "evidence": (
            "pursue a separation of our electrical distribution systems business|"
            "separate our electrical distributions systems business"
        ),
        "source_section": "1",
    },
    "q024": {
        "answer": (
            "Ford was about 13% and Volkswagen about 10% of 2024 net sales; the top ten "
            "customers were 67%."
        ),
        "evidence": (
            "ford and volkswagen constituted approximately 13% and 10%|"
            "top ten customers represented 67% of sales"
        ),
        "source_section": "1A",
    },
}

with open(PATH, encoding="utf-8-sig", newline="") as file:
    rows = list(csv.DictReader(file))

fields = list(rows[0])
seen = {(row["ticker"], row["fiscal_year"], row["question"]) for row in rows}
added = 0

for row in rows:
    if row["id"] in TEST_ROWS and not row["evidence"] and row["verified"] != "yes":
        row.update(TEST_ROWS[row["id"]])

for kind, ticker, year, question in QUESTIONS:
    if (ticker, str(year), question) in seen:
        continue
    number = len(rows) + 1
    row = dict.fromkeys(fields, "")
    row.update(
        id=f"q{number:03}",
        split="test" if number % 3 == 0 else "dev",
        type=kind,
        ticker=ticker,
        fiscal_year=year,
        question=question,
        answer="not found" if kind == "unsupported" else "",
        verified="no",
    )
    rows.append(row)
    added += 1

with open(PATH, "w", encoding="utf-8-sig", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=fields)
    writer.writeheader()
    writer.writerows(rows)

print(f"Added {added} questions, total {len(rows)}")