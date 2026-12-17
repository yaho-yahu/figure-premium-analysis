"""
'살까 말까 계산기' 페이지 만들기
- 템플릿: src/charts/calculator_template.html (/*__DATA__*/[] 자리에 피규어 목록을 넣음)
- 데이터: data/processed/figures.csv (+ 캐릭터 한국어 이름: data/manual/character_popularity.csv)
- 결과: site/final-deck/calculator/index.html (최종 덱에서 링크·시연)
사용법: python src/charts/build_calculator.py
"""
import csv
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KO_EXTRA = {"チェンソーマン": "체인소맨", "ボム": "봄", "祈本里香": "리카", "魔虚羅": "마허라", "髙羽史彦": "타카바",
            "天使の悪魔": "천사의 악마", "真人": "마히토", "錆兎": "사비토", "鬼舞辻無惨": "무잔", "ポチタ": "포치타", "宿儺": "스쿠나", "東堂葵": "토도 아오이", "コベニ": "코베니"}

def num(v):
    try:
        x = float(v)
        return None if math.isnan(x) else x
    except (TypeError, ValueError):
        return None

def main():
    ko = {r["character_ja"]: r["character_ko"] for r in csv.DictReader(open(ROOT / "data/manual/character_popularity.csv", encoding="utf-8-sig"))}
    ko.update(KO_EXTRA)
    rows = []
    for r in csv.DictReader(open(ROOT / "data/processed/figures.csv", encoding="utf-8-sig")):
        t, base, med = r["type"], num(r["base_jpy"]), num(r["median_jpy"])
        if not med:
            continue
        if t == "scale":
            name = " ".join(x for x in [r["maker"], r["scale"], r["version"]] if x)
        elif t == "nendoroid":
            name = "넨도로이드 " + r["figure_id"].split("-")[-1]
        else:
            name = r["name"]
        m = num(r["months_since_release"])
        rows.append({"id": r["figure_id"], "t": t, "ip": r["ip"], "ch": r["character"], "ko": ko.get(r["character"], ""),
                     "name": name, "base": round(base) if base else None, "med": round(med),
                     "ask": round(num(r["ask_median_jpy"])) if num(r["ask_median_jpy"]) else None,
                     "n": int(float(r["n_sales"])), "draw": round(num(r["draw_price_jpy"])) if num(r["draw_price_jpy"]) else None,
                     "age": round(m / 12, 1) if m is not None else None})
    tpl = (ROOT / "src/charts/calculator_template.html").read_text(encoding="utf-8")
    html = tpl.replace("/*__DATA__*/[]", json.dumps(rows, ensure_ascii=False).replace("</", "<\\/"))   # 데이터 속 '</'가 script 태그를 닫지 않게
    out = ROOT / "site/final-deck/calculator/index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    print(len(rows), "개 피규어 →", out.relative_to(ROOT), f"({len(html)//1024} KB)")
    print("한국어 이름 없는 캐릭터:", sorted({r["ch"] for r in rows if not r["ko"]}))

if __name__ == "__main__":
    main()
