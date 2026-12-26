import csv

PATH = "evals/golden.csv"

ROWS = {
    "q013": {
        "evidence": (
            "maintain and significantly grow our access to battery cells|"
            "there can be no assurance that we will be able to achieve these targets|"
            "prices and availability of raw materials such as lithium"
        ),
        "answer": (
            "Tesla needs much more battery cell supply; its own cell production may miss "
            "targets, and raw material prices and supply can be unstable."
        ),
        "source_section": "1A",
    },
    "q014": {
        "evidence": "employee headcount worldwide was 125,665",
        "answer": "125,665 employees worldwide as of December 31, 2024.",
        "source_section": "1",
    },
    "q016": {
        "evidence": (
            "defects that result in recall campaigns, increased warranty costs|"
            "remedy defects in vehicles that have been sold could be substantial|"
            "the cost of such recall campaigns could"
        ),
        "answer": (
            "Defects can cause recalls, higher warranty costs, launch delays and damage to "
            "Ford's reputation and results."
        ),
        "source_section": "1A",
    },
    "q017": {
        "evidence": "no longer fund cruise's robotaxi development work",
        "answer": (
            "In December 2024 GM decided to stop funding Cruise's robotaxi work and to focus "
            "on autonomous driving for personal vehicles."
        ),
        "source_section": "1",
    },
    "q019": {
        "evidence": (
            "equally-owned joint venture|"
            "established a joint venture|"
            "electrical architecture technology company"
        ),
        "answer": (
            "An equally owned joint venture formed in November 2024 to develop vehicle "
            "electrical architecture and software."
        ),
        "source_section": "1",
    },
    "q020": {
        "evidence": (
            "history of losses|"
            "incurred net losses since our inception|"
            "incurred substantial losses during our history|"
            "generated significant losses from operations"
        ),
        "answer": (
            "Rivian has had net losses since inception ($4.7B, $6.8B and $5.4B in 2021 to "
            "2023), expects more losses and may not become profitable."
        ),
        "source_section": "1A",
    },
    "q022": {
        "evidence": (
            "worldwide semiconductor shortage adversely impacted|"
            "significant disruption in the supply of these materials|"
            "global prices of copper, petroleum-based resin products, semiconductors"
        ),
        "answer": (
            "Supply disruption can cut production and raise costs; semiconductor price swings"
            " can hurt results, and a past shortage reduced vehicle production."
        ),
        "source_section": "1A",
    },
    "q023": {
        "evidence": (
            "distribution of 100% of the outstanding common stock of phinia|"
            "completed the previously announced spin-off"
        ),
        "answer": (
            "On July 3, 2023 BorgWarner spun off its Fuel Systems and Aftermarket segments as"
            " PHINIA; holders got 1 PHINIA share for every 5 BorgWarner shares."
        ),
        "source_section": "1",
    },
}

with open(PATH, encoding="utf-8-sig", newline="") as file:
    rows = list(csv.DictReader(file))

fields = list(rows[0])
if "evidence" not in fields:
    fields.insert(fields.index("answer") + 1, "evidence")

for row in rows:
    row.setdefault("evidence", "")
    if row["id"] in ROWS:
        row.update(ROWS[row["id"]])
        row["verified"] = "no"

with open(PATH, "w", encoding="utf-8-sig", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=fields)
    writer.writeheader()
    writer.writerows(rows)

print(f"Filled {len(ROWS)} rows")