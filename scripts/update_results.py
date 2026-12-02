import json, re
from datetime import datetime, timezone
from pathlib import Path
import requests

VEC = "https://www.vec.vic.gov.au/results/2026-results/region-election-page/region-summary-page/Northern-Victoria-Region-results"
reader = "https://r.jina.ai/http://www.vec.vic.gov.au/results/2026-results/region-election-page/region-summary-page/Northern-Victoria-Region-results"
response = requests.get(reader, headers={"User-Agent":"Mozilla/5.0"}, timeout=45)
response.raise_for_status()
source = response.text

def number(value):
    value = re.sub(r"[^0-9]", "", value or "")
    return int(value) if value else None

parties = []
for line in source.splitlines():
    if not line.strip().startswith("|"):
        continue
    cells = [c.strip() for c in line.strip().strip("|").split("|")]
    if len(cells) < 5 or not re.fullmatch(r"[A-M]", cells[0]):
        continue
    votes = number(cells[4])
    if votes is not None and cells[1]:
        parties.append({"party": cells[1], "votes": votes})

if not parties:
    raise RuntimeError("Could not parse any party totals from the VEC results page; refusing to publish an empty update.")

def find_total(label):
    match = re.search(label + r"[^0-9]{0,30}([0-9,]+)", source, re.I)
    return number(match.group(1)) if match else None

snapshot = {
    "checked_at": datetime.now(timezone.utc).isoformat(),
    "vec_updated": (re.search(r"Last updated:?\\s*([^\\n|]+)", source, re.I).group(1).strip()
                    if re.search(r"Last updated:?\\s*([^\\n|]+)", source, re.I) else None),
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
# Avoid duplicate points if the VEC totals have not changed.
if not history or {p["party"]: p["votes"] for p in history[-1]["parties"]} != {p["party"]: p["votes"] for p in parties}:
    history.append(snapshot)
    history = history[-1000:]
    path.write_text(json.dumps(history, indent=2) + "\\n")
    print(f"Saved new snapshot with {len(parties)} groups.")
else:
    print("No vote changes since the previous snapshot; history left unchanged.")
