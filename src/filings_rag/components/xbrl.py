import json
from datetime import date
from pathlib import Path

FACTS = Path("data/raw/facts")

# metric: (tags in order of preference, is it a full-year flow or a year-end balance)
METRICS = {
    "revenue": (["Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax"], "year"),
    "rnd": (["ResearchAndDevelopmentExpense"], "year"),
    "net_income": (["NetIncomeLoss"], "year"),
    "net_loss": (["ProfitLoss", "NetIncomeLoss"], "year"),
    "operating_income": (["OperatingIncomeLoss"], "year"),
    "capex": (
        ["PaymentsToAcquirePropertyPlantAndEquipment", "PaymentsToAcquireProductiveAssets"],
        "year",
    ),
    "assets": (["Assets"], "instant"),
    "cash": (["CashAndCashEquivalentsAtCarryingValue"], "instant"),
}


def load_facts(ticker):
    return json.loads((FACTS / f"{ticker}.json").read_text(encoding="utf-8"))


def is_match(row, year, kind):
    if row.get("form") != "10-K" or int(row["end"][:4]) != year:
        return False
    if kind == "instant":
        return "start" not in row
    if "start" not in row:
        return False
    days = (date.fromisoformat(row["end"]) - date.fromisoformat(row["start"])).days
    return 340 <= days <= 380


def lookup(facts, metric, year):
    tags, kind = METRICS[metric]
    for tag in tags:
        units = facts["facts"]["us-gaap"].get(tag, {}).get("units", {})
        rows = [row for row in units.get("USD", []) if is_match(row, year, kind)]
        if rows:
            first = min(rows, key=lambda row: row["filed"])
            return {"value": first["val"], "tag": tag, "end": first["end"], "accn": first["accn"]}
    return None