"""Build the static catalogue from the text extracted from SELAE's official PDF."""
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

source = Path(sys.argv[1])
text = source.read_text(encoding="utf-8")
major = {
    "11076": ("g", 400000), "41078": ("s", 125000),
    "65539": ("ter", 50000), "83256": ("cu", 20000),
    "63042": ("cu", 20000), "46081": ("q", 6000),
    "80438": ("q", 6000), "94529": ("q", 6000),
    "91256": ("q", 6000), "09445": ("q", 6000),
    "54028": ("q", 6000), "68127": ("q", 6000),
    "42599": ("q", 6000),
}
entries = defaultdict(list)
counts = Counter()
for number, markers, amount in re.findall(r"^(\d{5})\s+([. act]+?)\s+(\d+)\s*$", text, re.M):
    letters = re.findall(r"[act]", markers)
    if len(letters) > 1 or int(amount) % 10:
        raise ValueError(f"Unexpected component: {number} {markers} {amount}")
    kind = letters[0] if letters else "p"
    entries[int(number)].append([kind, int(amount) // 10])
    counts[kind] += 1
if counts != {"p": 1794, "t": 2997, "c": 495, "a": 6} or len(entries) != 5208:
    raise ValueError(f"Incomplete official list: {counts}, {len(entries)} numbers")

for number, (kind, amount) in major.items():
    pattern = rf"(?m)^{number}\s*\n\s*([\d.]+)\s*\n(?:DE )?EUROS"
    match = re.search(pattern, text)
    if not match or int(match.group(1).replace(".", "")) != amount * 10:
        raise ValueError(f"Major prize does not match official list: {number}")
    entries[int(number)].append([kind, amount])

if not re.search(r"reintegro de 200 euros.*?terminen en 6.*?excepción del que ha obtenido el premio mayor", text, re.S):
    raise ValueError("Official refund rule not found")
for number in range(6, 100000, 10):
    if number != 11076:
        entries[number].append(["r", 20])
records = [[number, *components] for number, components in sorted(entries.items())]
if sum(len(row) - 1 for row in records) != 15304:
    raise ValueError("Incorrect component count")
if sum(amount for row in records for _, amount in row[1:]) != 1400000:
    raise ValueError("Incorrect total per décimo across a series")

data = {
    "source": "https://www.loteriasyapuestas.es/f/loterias/documentos/Loter%C3%ADa%20Nacional/listas%20de%20premios/SM_LISTAOFICIAL.A2026.S102.pdf",
    "draw": "2026-102", "unit": "EUR/decimo",
    "componentCounts": dict(counts, major=13, reintegro=9999),
    "records": records,
}
Path("assets/prize-catalog.json").write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
print(f"{len(records)} numbers; 15304 components; 1400000 EUR per décimo across a series")
