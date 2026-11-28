#!/usr/bin/env python3
"""Rebuild generated-data/ (consumed by the browser extension) from the company CSV folders."""
import csv, json, re, shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "generated-data"
SOURCE = "https://github.com/liquidslr/leetcode-company-wise-problems"
PERIODS = {  # csv file name -> label shown in the extension
    "1. Thirty Days.csv": "30 days",
    "2. Three Months.csv": "3 months",
    "3. Six Months.csv": "6 months",
    "4. More Than Six Months.csv": "More than 6 months",
    "5. All.csv": "All time",
}

def slugify(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")

def num(v):
    f = float(v)
    return int(f) if f == int(f) else f

def read_period(company, label, path):
    rows = []
    with path.open(newline="", encoding="utf-8-sig") as fh:
        for r in csv.DictReader(fh):
            url = (r.get("Link") or "").strip()
            pct = float(r["Frequency"])
            rows.append({
                "id": url.rstrip("/").rsplit("/", 1)[-1],
                "frequency": num(round(pct / 100, 4)),
                "frequencyPercent": pct,
                "difficulty": r["Difficulty"].strip().capitalize(),
                "problemUrl": url,
                "problemName": r["Title"].strip(),
                "acceptance": float(r["Acceptance Rate"]),
                "companyName": company,
                "duration": label,
                "topics": [t.strip() for t in (r.get("Topics") or "").split(",") if t.strip()],
            })
    return rows

def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "companies").mkdir(parents=True)
    index = []
    for folder in sorted(p for p in ROOT.iterdir() if p.is_dir() and not p.name.startswith(".") and p.name not in ("generated-data", "scripts")):
        periods = {}
        for fname, label in PERIODS.items():
            f = folder / fname
            if f.exists():
                rows = read_period(folder.name, label, f)
                if rows:
                    periods[label] = rows
        if not periods:
            continue
        slug = slugify(folder.name)
        (OUT / "companies" / f"{slug}.json").write_text(
            json.dumps({"company": folder.name, "source": SOURCE, "periods": periods}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        index.append({"name": folder.name, "slug": slug, "file": f"companies/{slug}.json",
                      "periods": list(periods), "problemCount": sum(len(v) for v in periods.values())})
    (OUT / "index.json").write_text(json.dumps({
        "source": SOURCE, "attribution": "Dataset originally maintained by liquidslr.", "companies": index,
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Generated {len(index)} companies")

if __name__ == "__main__":
    main()
