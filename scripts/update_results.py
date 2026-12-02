import json, re
from datetime import datetime, timezone
from pathlib import Path
import requests

VEC = "https://www.vec.vic.gov.au/results/2026-results/region-election-page/region-summary-page/Northern-Victoria-Region-results"
reader = "https://r.jina.ai/https://www.vec.vic.gov.au/results/2026-results/region-election-page/region-summary-page/Northern-Victoria-Region-results"
response = requests.get(reader, headers={"User-Agent": "Mozilla/5.0", "X-No-Cache": "true", "X-Cache-Tolerance": "0", "Cache-Control": "no-cache"}, timeout=45)
response.raise_for_status()
source = response.text

def number(value):
    digits = re.sub(r"[^0-9]", "", value or "")
    return int(digits) if digits else None

parties = []
for line in source.splitlines():
    if not line.strip().startswith("|"):
        continue
    cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
    if len(cells) < 5 or not re.fullmatch(r"[A-M]", cells[0]):
        continue
    votes = number(cells[4])
    if votes is not None and cells[1]:
        parties.append({"party": cells[1], "votes": votes})

if not parties:
    raise RuntimeError("Could not parse party totals from the VEC results page; refusing to publish an empty update.")

def find_total(label):
    match = re.search(label + r"[^0-9]{0,30}([0-9,]+)", source, re.I)
    return number(match.group(1)) if match else None

updated_match = re.search(r"Last updated:?\s*([^\n|]+)", source, re.I)
snapshot = {
    "checked_at": datetime.now(timezone.utc).isoformat(),
    "vec_updated": updated_match.group(1).strip() if updated_match else None,
    "formal": find_total(r"Formal votes"),
    "total": find_total(r"Total votes"),
    "parties": parties,
    "source": VEC
}

path = Path("data/history.json")
path.parent.mkdir(parents=True, exist_ok=True)
try:
    history = json.loads(path.read_text())
except (FileNotFoundError, json.JSONDecodeError):
    history = []

latest_totals = {p["party"]: p["votes"] for p in parties}
previous_totals = {p["party"]: p["votes"] for p in history[-1]["parties"]} if history else None
if not history or latest_totals != previous_totals or any(snapshot[k] != history[-1].get(k) for k in ("formal", "total", "vec_updated")):
    history.append(snapshot)
    path.write_text(json.dumps(history[-1000:], indent=2) + "\n")
    print(f"Saved new snapshot with {len(parties)} groups.")
else:
    print("No vote changes since the previous snapshot; history left unchanged.")
