"""Download NHTSA's recall files and keep one line per recall in archive/.
    python3 scripts/fetch.py        (standard library only)

The two flat files (recalls up to 2009, and since 2010) unzip to about 400 MB, with one line per make, model
and model year and the units figure repeated on each. They are read as a stream and are not kept. Writes:
  flat-recalls.csv.gz   one line per recall from the flat files; makes and components joined, model years as a range
  portal-recalls.csv.gz short subject line and share repaired, from the US DOT data portal's copy of the same list
  RCL.txt               NHTSA's description of the flat file's columns
  sources.json          URL, bytes, sha256 and date of every download
Stops if a line has the wrong number of columns or a recall's units, date, type or maker differ between its lines.
"""
import csv, datetime, gzip, hashlib, io, json, pathlib, tempfile, time, urllib.parse, urllib.request, zipfile

ARCHIVE = pathlib.Path(__file__).resolve().parent.parent / "archive"
UA = "datahub-commons-refresh/1.0 (+https://github.com/datasets; hello@datahub.io)"
FLAT = "https://static.nhtsa.gov/odi/ffdd/rcl/"
PORTAL = "https://datahub.transportation.gov/resource/6axg-epim.json"
COLUMNS = 29
# position in the flat file (RCL.txt counts from 1): these must be the same on every line of a recall
SAME = {"manufacturer": 7, "type": 10, "units": 11, "initiated_by": 13, "report_date": 15, "do_not_drive": 27, "park_outside": 28}
files = []


def check(ok, msg):
    if not ok:
        raise SystemExit(f"fetch: {msg}")


def download(url, out):
    for attempt in range(1, 6):
        try:
            out.seek(0)
            out.truncate()
            sha, size = hashlib.sha256(), 0
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=120) as r:
                while chunk := r.read(1 << 20):
                    out.write(chunk)
                    sha.update(chunk)
                    size += len(chunk)
            break
        except Exception as e:  # noqa: BLE001 - retry network errors, then fail loudly
            check(attempt < 5, f"{url}: {e}")
            time.sleep(5 * attempt)
    out.seek(0)
    files.append({"url": url, "bytes": size, "sha256": sha.hexdigest()})
    print(f"{url}: {size} bytes")
    time.sleep(1)


def write_gz(name, rows):
    text = io.StringIO()
    w = csv.DictWriter(text, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    (ARCHIVE / name).write_bytes(gzip.compress(text.getvalue().encode(), 9, mtime=0))  # same data, same bytes
    print(f"{name}: {len(rows)} recalls")


ARCHIVE.mkdir(exist_ok=True)
with open(ARCHIVE / "RCL.txt", "w+b") as f:
    download(FLAT + "RCL.txt", f)

recalls = {}
for name in ("FLAT_RCL_PRE_2010.zip", "FLAT_RCL_POST_2010.zip"):
    with tempfile.TemporaryFile() as tmp:
        download(FLAT + name, tmp)
        z = zipfile.ZipFile(tmp)
        check(len(z.namelist()) == 1, f"{name} holds {z.namelist()}")
        lines = 0
        with z.open(z.namelist()[0]) as raw:
            for line in raw:
                line = line.decode("cp1252", "replace").rstrip("\r\n")
                if not line:  # a handful of empty lines in the older file
                    continue
                p = [c.strip() for c in line.split("\t")]
                check(len(p) == COLUMNS, f"{name}: a line has {len(p)} columns, not {COLUMNS}")
                lines += 1
                same = {k: p[i] for k, i in SAME.items()}
                r = recalls.setdefault(p[1], {**same, "makes": {}, "components": {}, "years": set()})
                check(all(r[k] == v for k, v in same.items()), f"{p[1]}: its lines disagree")
                r["makes"][p[2]] = r["components"][p[6]] = True
                if p[4].isdigit() and 1900 < int(p[4]) < 9999:  # 9999 means unknown or not applicable
                    r["years"].add(int(p[4]))
        check(lines > 60000, f"{name}: only {lines} lines")
write_gz("flat-recalls.csv.gz", [
    {"recall_number": n, **{k: r[k] for k in SAME}, "makes": "; ".join(sorted(r["makes"])),
     "components": "; ".join(sorted(r["components"])), "model_year_from": min(r["years"], default=""),
     "model_year_to": max(r["years"], default="")} for n, r in sorted(recalls.items())])

with tempfile.TemporaryFile() as tmp:
    query = {"$select": "nhtsa_id,subject,potentially_affected,completion_rate", "$order": "nhtsa_id", "$limit": 100000}
    download(PORTAL + "?" + urllib.parse.urlencode(query), tmp)
    portal = json.load(tmp)
check(30000 < len(portal) < 100000, f"portal has {len(portal)} rows")
write_gz("portal-recalls.csv.gz", [
    {"recall_number": r["nhtsa_id"], "subject": r.get("subject", ""), "units": r.get("potentially_affected", ""),
     "completion_rate": r.get("completion_rate", "")} for r in portal])
meta = {"retrieved": datetime.date.today().isoformat(), "userAgent": UA, "files": files}
(ARCHIVE / "sources.json").write_text(json.dumps(meta, indent=2) + "\n")
