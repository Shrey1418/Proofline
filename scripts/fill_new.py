import csv

PATH = "evals/golden.csv"

# id: (answer in full dollars, Item number)
NUMERIC = {
    "q031": ("122070000000", "8"),
    "q032": ("16513000000", "8"),
    "q033": ("176191000000", "8"),
    "q034": ("23356000000", "8"),
    "q035": ("281284000000", "8"),
    "q036": ("6008000000", "7"),
    "q037": ("4434000000", "8"),
    "q038": ("1613000000", "8"),
    "q039": ("1842000000", "8"),
    "q040": ("536000000", "8"),
}

# evidence phrases are split by |, any one counts
TEXT = {}


def add(key, item, evidence, answer):
    TEXT[key] = {"source_section": item, "evidence": evidence, "answer": answer}


add(
    "q041",
    "1A",
    "highly dependent on the services of elon musk",
    "Tesla is highly dependent on Musk, who does not give Tesla his full time and also "
    "runs other ventures.",
)
add(
    "q042",
    "1",
    "energy generation and storage segment includes the design, manufacture, installation",
    "Design, manufacture, installation, sales and leasing of solar and energy storage "
    "products, related services and solar incentives.",
)
add(
    "q043",
    "1",
    "ford blue primarily includes the sale of ford and lincoln internal combustion engine",
    "Sales of Ford and Lincoln petrol, diesel and hybrid vehicles, parts, accessories and "
    "digital services for retail customers.",
)
add(
    "q044",
    "1C",
    "unauthorized parties attempt, among other things, to disrupt",
    "Attacks that disrupt service or operations, misuse systems, disclose data or harm "
    "Ford, customers, suppliers and dealers.",
)
add(
    "q045",
    "7",
    "uaw ratified a new collective bargaining agreement|which continues through april 30, 2028",
    "The UAW ratified a new agreement on November 16, 2023, running to April 30, 2028, "
    "with wage increases and other benefits.",
)
add(
    "q046",
    "1C",
    "cybersecurity management board that brings together|"
    "risk and cybersecurity committee with specific responsibility",
    "A CISO leads the program, a Cybersecurity Management Board monitors risk and a Board "
    "committee oversees it.",
)
add(
    "q047",
    "1",
    "r2 is rivian's all-new midsize suv|expect customer deliveries of r2 vehicles to begin|"
    "expect customer deliveries of the r2 to begin|start customer deliveries of r2",
    "R2 is a five-seat midsize SUV, with customer deliveries expected in Q2 2026.",
)
add(
    "q048",
    "1",
    "amazon has ordered an initial volume of 100,000 edvs|"
    "design, develop, manufacture, and supply edvs",
    "Amazon is the first commercial customer and co-designed the delivery van; it ordered "
    "an initial 100,000 vans, subject to change.",
)
add(
    "q049",
    "1",
    "technologies and services to enhance vehicle safety, security, comfort and convenience",
    "Technology for vehicle safety, security and comfort, such as sensing systems, control "
    "units, software and autonomous driving.",
)
add(
    "q050",
    "1",
    "common equity interest in motional from 50%",
    "Aptiv's common equity interest in Motional fell from 50% to about 15% in May 2024.",
)
add(
    "q051",
    "1A",
    "manufacturing lines are located in china|"
    "majority of our manufacturing and distribution facilities are in mexico, china|"
    "weakness in north america, europe, china",
    "Rising labor costs, political, social and economic instability, tariffs and economic "
    "weakness that cuts vehicle production.",
)
add(
    "q052",
    "1",
    "turbos & thermal technologies, drivetrain & morse systems, powerdrive systems",
    "Turbos & Thermal Technologies, Drivetrain & Morse Systems, PowerDrive Systems and "
    "Battery & Charging Systems.",
)
add(
    "q053",
    "1A",
    "electric vehicle adoption volatility",
    "EV adoption is volatile across regions, and BorgWarner's portfolio strategy may not "
    "succeed.",
)
add(
    "q054",
    "1",
    "next phase of our charging forward strategy|next phase of its charging forward strategy",
    "Grow eProducts profitably while getting the most from the Foundational portfolio, "
    "targeting over $10 billion eProduct sales by 2027.",
)

with open(PATH, encoding="utf-8-sig", newline="") as file:
    rows = list(csv.DictReader(file))

filled = 0
for row in rows:
    if row["verified"] == "yes":
        continue
    if row["id"] in NUMERIC:
        row["answer"], row["source_section"] = NUMERIC[row["id"]]
    elif row["id"] in TEXT:
        row.update(TEXT[row["id"]])
    else:
        continue
    filled += 1

with open(PATH, "w", encoding="utf-8-sig", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)

print(f"Filled {filled} rows")