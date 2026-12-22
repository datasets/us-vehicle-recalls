"""Build data/recalls.csv, data/by-year.csv and data/by-maker.csv from archive/.
    python3 scripts/build.py        (standard library only)

Each recall is counted once. Stops if a recall number repeats or can't be read, a year is missing, a code is new,
NHTSA's two copies of the list disagree, the makers don't add up to the year, or the yearly totals drift from the
ones NHTSA has published. Missing stays blank, never 0.
"""
import collections, csv, datetime, gzip, io, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
TYPES = {"V": "vehicle", "E": "equipment", "T": "tire", "C": "child seat", "I": "other", "X": "other"}
STARTED = {"MFR": "manufacturer", "ODI": "NHTSA defects office", "OVSC": "NHTSA compliance office", "": ""}
# NHTSA's own yearly totals for vehicle recalls (2021 Recalls Annual Report, "Vehicle Recall Summary by Year"):
# recalls, vehicles. Later corrections move them slightly, so they are checked to within 1%.
PUBLISHED = {
    2001: (453, 13626263), 2002: (434, 18435673), 2003: (527, 19062913), 2004: (600, 30806580), 2005: (562, 18962510),
    2006: (490, 11203534), 2007: (587, 14816417), 2008: (683, 10207696), 2009: (491, 16125894), 2010: (647, 19691419),
    2011: (597, 13612039), 2012: (582, 16486229), 2013: (628, 20260042), 2014: (771, 50032376), 2015: (862, 49856957),
    2016: (919, 50196684), 2017: (810, 30727783), 2018: (912, 29455608), 2019: (880, 38597723), 2020: (786, 31625729),
    2021: (987, 28868636)}
# One name for each big maker, whatever company name it filed under. First match wins; matched on the upper-case name.
MAKERS = [(re.compile(p), name) for p, name in [
    (r"^FORD M(OTOR|TR) CO", "Ford"),
    (r"^(GENERAL MOTORS|GEN MTRS)", "General Motors"),
    (r"^DAIMLERCHRYSLER (COMM|MANUF)", "DaimlerChrysler buses and vans"),
    (r"^(DAIMLER)?CHRYSLER", "Chrysler (Stellantis)"),
    (r"^(HONDA \(|AMERICAN HONDA)", "Honda"),
    (r"^TOYOTA MOTOR", "Toyota"),
    (r"^GULF STATES TOYOTA", "Gulf States Toyota (distributor)"),
    (r"^SOUTHEAST TOYOTA", "Southeast Toyota (distributor)"),
    (r"^NISSAN NORTH", "Nissan"),
    (r"^HYUNDAI (MOTOR|CARIB)", "Hyundai"),
    (r"^KIA ", "Kia"),
    (r"^VOLKSWAGEN", "Volkswagen"),
    (r"^(BMW OF|BAYERISCHE MOTOREN)", "BMW"),
    (r"^(MERCEDES-BENZ USA|DAIMLER VANS)", "Mercedes-Benz"),
    (r"^SUBARU", "Subaru"),
    (r"^MAZDA", "Mazda"),
    (r"^MITSUBISHI FUSO", "Mitsubishi Fuso"),
    (r"^MITSUBISHI", "Mitsubishi"),
    (r"^(AMERICAN )?SUZUKI MOTOR", "Suzuki"),
    (r"^ISUZU", "Isuzu"),
    (r"^VOLVO (CARS?|OF AMERICA)\b", "Volvo Cars"),
    (r"^VOLVO (GM HEAVY |)TRUCK", "Volvo Trucks"),
    (r"^(JAGUAR|LAND ROVER|RANGE ROVER|ROVER GROUP|AUSTIN ROVER)", "Jaguar Land Rover"),
    (r"^TESLA", "Tesla"),
    (r"^PORSCHE", "Porsche"),
    (r"^SAAB CARS", "Saab"),
    (r"^LUCID", "Lucid"),
    (r"^RIVIAN", "Rivian"),
    (r"^FIAT MOTORS", "Fiat"),
    (r"^THOMAS BUILT", "Thomas Built Buses"),
    (r"^GRAND DESIGN", "Grand Design RV"),
    (r"^KZRV", "KZ RV"),
    (r"^(DAIMLER TRUCKS|FREIGHTLINER)", "Daimler Trucks (Freightliner)"),
    (r"^(NAVISTAR|INTERNATIONAL (HARVESTER|TRUCK|MOTORS))", "International (Navistar)"),
    (r"^PACCAR", "PACCAR (Kenworth, Peterbilt)"),
    (r"^MACK TRUCKS", "Mack Trucks"),
    (r"^HARLEY-DAVIDSON", "Harley-Davidson"),
    (r"^KEYSTONE RV", "Keystone RV"),
    (r"^FOREST RIVER", "Forest River"),
    (r"^JAYCO", "Jayco"),
    (r"^WINNEBAGO", "Winnebago"),
    (r"^BLUE BIRD", "Blue Bird"),
    (r"^YAMAHA", "Yamaha"),
    (r"^KAWASAKI", "Kawasaki"),
    (r"^POLARIS (IND|INC)", "Polaris"),
    (r"^FLEETWOOD", "Fleetwood"),
    (r"^THOR MOTOR", "Thor Motor Coach"),
]]
BIG, REST = 100000, "All other makers"  # by-maker.csv names a maker that recalled this many vehicles in any year


def check(ok, msg):
    if not ok:
        raise SystemExit(f"build: {msg}")


def load(name, columns):
    rows = list(csv.DictReader(io.StringIO(gzip.decompress((ROOT / "archive" / name).read_bytes()).decode())))
    check(rows and columns == list(rows[0]), f"{name}: columns changed")
    check(len(rows) == len({r["recall_number"] for r in rows}), f"{name}: a recall number repeats")
    return {r["recall_number"]: r for r in rows}


def fold(name):
    return re.sub(r"[^A-Z0-9]+", " ", re.sub(r"\b(INC|LLC|CORP|CORPORATION|INCORPORATED|CO|COMPANY|LTD|LIMITED|LP)\b", "",
                  name.upper().replace(".", ""))).strip()


flat = load("flat-recalls.csv.gz", ["recall_number", "manufacturer", "type", "units", "initiated_by", "report_date",
                                    "do_not_drive", "park_outside", "makes", "components", "model_year_from", "model_year_to"])
portal = load("portal-recalls.csv.gz", ["recall_number", "subject", "units", "completion_rate"])
both = flat.keys() & portal.keys()
check(len(both) > 0.998 * len(flat), f"only {len(both)} of {len(flat)} recalls are in the portal's copy")
differ = [n for n in both if int(flat[n]["units"] or 0) != int(portal[n]["units"] or 0)]
check(len(differ) <= 30, f"the two copies give different units for {len(differ)} recalls, such as {differ[:3]}")

latest = {}  # the newest spelling of each manufacturer's name
for r in sorted(flat.values(), key=lambda r: r["report_date"]):
    latest[fold(r["manufacturer"])] = r["manufacturer"]


def maker(name):
    return next((m for p, m in MAKERS if p.search(name.upper())), latest[fold(name)])


def components(text):
    parts = {re.sub(r" \(ESC\)$", "", c.split(":")[0].strip()) for c in text.split("; ")}
    return "; ".join(sorted(p.capitalize() for p in parts if p))


recalls = []
for n, r in flat.items():
    check(re.fullmatch(r"\d\d[VETCIX][0-9A-Z]{6}", n) and n[2] == r["type"], f"recall number {n}, type {r['type']}")
    check(r["initiated_by"] in STARTED, f"{n}: started by {r['initiated_by']}")
    check(r["units"].isdigit() and int(r["units"]) < 50_000_000, f"{n}: units {r['units']}")
    check({r["do_not_drive"], r["park_outside"]} <= {"Yes", "No"}, f"{n}: warnings changed")
    date = datetime.datetime.strptime(r["report_date"], "%Y%m%d").date()
    check(datetime.date(1966, 1, 1) <= date <= datetime.date.today() + datetime.timedelta(1), f"{n}: date {date}")
    p = portal.get(n, {})
    done = float(p["completion_rate"]) if p.get("completion_rate") else None
    recalls.append({
        "recall_number": n, "year": int(n[:2]) + (1900 if n[:2] >= "66" else 2000), "report_date": date.isoformat(),
        "type": TYPES[r["type"]], "maker": maker(r["manufacturer"]), "manufacturer": r["manufacturer"],
        "makes": r["makes"], "model_year_from": r["model_year_from"], "model_year_to": r["model_year_to"],
        "units": int(r["units"]) or "",  # 0 in the source means the number was not known or not given
        "component": components(r["components"]), "subject": p.get("subject", ""), "initiated_by": STARTED[r["initiated_by"]],
        "do_not_drive": r["do_not_drive"].lower(), "park_outside": r["park_outside"].lower(),
        "repaired_percent": done if done is not None and done <= 100 else ""})  # three small recalls say over 100%
recalls.sort(key=lambda r: (r["year"], r["report_date"], r["recall_number"]))
years = sorted({r["year"] for r in recalls})
check(years == list(range(1966, years[-1] + 1)) and years[-1] >= 2026, f"years {years[0]}-{years[-1]} have gaps")

by_year = []
for y in years:
    row = {"year": y}
    for kind, a, b in (("vehicle", "vehicle_recalls", "vehicles"), ("equipment", "equipment_recalls", "equipment_items"),
                       ("tire", "tire_recalls", "tires"), ("child seat", "child_seat_recalls", "child_seats")):
        units = [r["units"] or 0 for r in recalls if r["year"] == y and r["type"] == kind]
        row[a], row[b] = len(units), sum(units)
    row["last_report_date"] = max(r["report_date"] for r in recalls if r["year"] == y)
    by_year.append(row)
    if y in PUBLISHED:
        for mine, theirs in zip((row["vehicle_recalls"], row["vehicles"]), PUBLISHED[y]):
            check(abs(mine - theirs) <= 0.01 * theirs, f"{y}: {mine} against {theirs} published by NHTSA")

count, units = collections.Counter(), collections.Counter()
for r in recalls:
    if r["type"] == "vehicle":
        count[r["year"], r["maker"]] += 1
        units[r["year"], r["maker"]] += r["units"] or 0
big = {m for (y, m), u in units.items() if u >= BIG}
small = collections.Counter(), collections.Counter()
for (y, m) in count:
    if m not in big:
        small[0][y] += count[y, m]
        small[1][y] += units[y, m]
by_maker = [{"year": y, "maker": m, "vehicle_recalls": count[y, m], "vehicles": units[y, m]} for y, m in count if m in big]
by_maker += [{"year": y, "maker": REST, "vehicle_recalls": small[0][y], "vehicles": small[1][y]} for y in years if small[0][y]]
by_maker.sort(key=lambda r: (r["year"], r["maker"] == REST, -r["vehicles"], r["maker"]))
for row in by_year:
    mine = [r for r in by_maker if r["year"] == row["year"]]
    check(sum(r["vehicles"] for r in mine) == row["vehicles"] and sum(r["vehicle_recalls"] for r in mine) == row["vehicle_recalls"],
          f"{row['year']}: makers don't add up")

for name, data in (("recalls", recalls), ("by-year", by_year), ("by-maker", by_maker)):
    with open(ROOT / "data" / f"{name}.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(data[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(data)
    print(f"data/{name}.csv: {len(data)} rows, {years[0]}-{years[-1]}")
