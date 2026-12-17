"""최종 덱용 데이터 파일 만들기 → site/final-deck/assets/js/data.js
- AGE: 스케일·넨도 (발매 후 개월, 프리미엄율) 점들 + 1년 구간 가운데값 선
- TYPES: 유형별 프리미엄율 가운데값 (3장 가격 사다리)
사용법: python src/charts/build_deck_data.py
"""
import csv, json, statistics
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
rows = list(csv.DictReader(open(ROOT / "data/processed/figures.csv", encoding="utf-8-sig")))
pts, by = [], {}
for r in rows:
    if r["premium_rate"] == "":
        continue
    by.setdefault(r["type"], []).append(float(r["premium_rate"]))
    if r["type"] in ("scale", "nendoroid") and r["months_since_release"] != "":
        pts.append([int(float(r["months_since_release"])), round(float(r["premium_rate"]), 3), 1 if r["type"] == "nendoroid" else 0])
bins = {}
for m, p, _ in pts:
    bins.setdefault(m // 12, []).append(p)
line = [[k * 12 + 6, round(statistics.median(v), 3)] for k, v in sorted(bins.items())]
types = {k: round(statistics.median(v), 3) for k, v in by.items()}
out = ROOT / "site/final-deck/assets/js/data.js"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text("// 자동 생성: src/charts/build_deck_data.py (실제 데이터)\nwindow.DECK_DATA = " +
               json.dumps({"age": pts, "ageLine": line, "types": types, "n": len(pts)}, ensure_ascii=False) + ";\n", encoding="utf-8")
print("점", len(pts), "| 구간선", line, "| 유형", types)
