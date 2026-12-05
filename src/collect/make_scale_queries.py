"""
스케일 피규어 '상품명 재검색'용 야후 옥션 검색어 만들기 (2026-12-04)
-----------------------------------------------------------------
- 대상 ① 분석용 42개(data/manual/scale_check.csv) ② 낙찰 3~4건이라 빠졌던 후보(scale_figures.csv)
- 검색어 = 작품명 + 캐릭터 + 제조사(일본어) [+ 스케일]  ※ 버전은 넣지 않음 → 같은 캐릭터·제조사의
  여러 버전을 한 번에 받고, 정제 단계에서 제목으로 나눈다
- 묶음·경품 섞임 방지: -まとめ -セット -一番くじ -プライズ
결과: src/collect/scale_queries_20261204.csv (figure_keys = 이 검색어로 커버하는 피규어 열쇠들)
"""
import csv
from collections import OrderedDict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
IP = {"귀멸의 칼날": "鬼滅の刃", "주술회전": "呪術廻戦", "체인소 맨": "チェンソーマン"}
MAKER = {  # 한국어 표기 → 야후 제목에 흔히 쓰이는 일본어/영문 표기
    "아니플렉스": "アニプレックス", "알터": "アルター", "프리잉 B-style": "B-style",
    "코토부키야 ARTFX J": "ARTFX J", "후류 F:NEX": "F:NEX", "eStream 시부야 스크램블": "渋谷スクランブル",
    "세가 S-FIRE": "S-FIRE", "팻 컴퍼니": "ファット・カンパニー", "퍼니나이츠": "ファニーナイツ",
    "메가하우스": "メガハウス", "디자인코코": "デザインココ", "AMAKUNI(호비재팬)": "AMAKUNI",
    "벨파인": "ベルファイン", "굿스마일": "グッドスマイル",
}
EXCL = " -まとめ -セット -一番くじ -プライズ"

def key_parts(k):
    ip, ch, mk, sc, ver = (k.split("|") + [""] * 5)[:5]
    return ip, ch, mk, sc, ver

targets = [r["figure_key"] for r in csv.DictReader(open(ROOT / "data/manual/scale_check.csv", encoding="utf-8-sig"))]
n_main = len(targets)
for r in csv.DictReader(open(ROOT / "data/processed/scale_figures.csv", encoding="utf-8-sig")):
    if 3 <= int(r["n_sales"]) <= 4 and r["maker"] != "제조사미상" and r["figure_key"] not in targets:
        targets.append(r["figure_key"])

queries = OrderedDict()   # 검색어 → 피규어 열쇠 목록
for k in targets:
    ip, ch, mk, sc, ver = key_parts(k)
    if mk not in MAKER:
        print("제조사 표기 없음, 건너뜀:", k); continue
    q = f"{IP[ip]} {ch} {MAKER[mk]}"
    if mk in ("아니플렉스", "프리잉 B-style"):   # 같은 제조사가 다른 스케일도 내서 스케일을 붙임
        q += f" {sc}"
    queries.setdefault(q + EXCL, []).append(k)

out = ROOT / "src/collect/scale_queries_20261204.csv"
with open(out, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f); w.writerow(["query", "group", "figure_keys"])
    for q, ks in queries.items():
        grp = "main" if any(k in targets[:n_main] for k in ks) else "extra"
        w.writerow([q, grp, " || ".join(ks)])
print(f"피규어 {len(targets)}개 → 검색어 {len(queries)}개 (main {sum(1 for ks in queries.values() if any(k in targets[:n_main] for k in ks))})")
