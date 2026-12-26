import csv

PATH = "evals/golden.csv"

with open(PATH, encoding="utf-8-sig", newline="") as file:
    rows = list(csv.DictReader(file))

fields = list(rows[0])
if "evidence" not in fields:
    fields.insert(fields.index("answer") + 1, "evidence")

for row in rows:
    row.setdefault("evidence", "")
    if row["id"] == "q014":
        row["answer"] = ""

with open(PATH, "w", encoding="utf-8-sig", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=fields)
    writer.writeheader()
    writer.writerows(rows)