"""
스케일 피규어(야후 낙찰 묶음) ↔ Figgy 상품 정보 연결
------------------------------------------------------
scale_figures.csv의 피규어마다 Figgy 상품 중에서
  같은 작품 · 같은 캐릭터 · 같은 스케일 · 같은 제조사 · 버전 단어 일치
를 점수로 매겨 가장 잘 맞는 상품 하나를 고른다.
점수가 낮거나 1등이 여러 개면 '확인필요'로 표시 → 사람이 확인.

입력: data/processed/scale_figures.csv, data/raw/figgy_items_*.jsonl
출력: data/processed/scale_figures_matched.csv
사용법: python src/collect/match_figgy.py
"""
import csv
import glob
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROC = ROOT / "data" / "processed"

# group_scale.py의 제조사 이름 → Figgy 제조사/브랜드 표기에서 찾을 정규식
MAKER_RE = {
    "코토부키야 ARTFX J": r"コトブキヤ|壽屋|ARTFX",
    "eStream 시부야 스크램블": r"eStream|イーストリーム|アルファサテライト|SHIBUYA SCRAMBLE",
    "후류 F:NEX": r"フリュー|F:NEX|FuRyu",
    "프리잉 B-style": r"FREEing|フリーイング",
    "팻 컴퍼니": r"ファット|Phat",
    "메가하우스": r"メガハウス",
    "쓰리제로 FigZero": r"threezero|スリーゼロ",
    "퍼니나이츠": r"アオシマ|FunnyKnights|ファニーナイツ",
    "테니톨": r"TENITOL|フリュー",
    "알터": r"アルター|ALTER",
    "세가 S-FIRE": r"セガ|SEGA|S-FIRE",
    "AMAKUNI(호비재팬)": r"ホビージャパン|AMAKUNI",
    "디자인코코": r"デザインココ|DesignCOCO",
    "벨파인": r"ベルファイン|BellFine",
    "프라임1": r"プライム1|Prime ?1",
    "클레이넬": r"claynel|クレーネル",
    "Myethos": r"Myethos",
    "ASMUS TOYS": r"ASMUS",
    "굿스마일": r"グッドスマイル",
    "아니플렉스": r"アニプレックス|Aniplex|ANIPLEX",
}
# 버전 이름 → Figgy 상품명에서 찾을 정규식
VER_RE = {
    "玖ノ型": r"玖ノ型|奥義", "爆血": r"爆血", "生生流転": r"生生流転", "懐玉・玉折": r"懐玉|玉折",
    "渋谷事変": r"渋谷事変", "死滅回游": r"死滅", "無限列車": r"無限列車", "遊郭": r"遊郭",
    "刀鍛冶": r"刀鍛冶", "バニー": r"バニー", "完全版": r"完全版", "DX": r"DX", "私服": r"私服",
    "メイド": r"メイド", "劇場版": r"劇場版|0",
}
LIMITED_RE = r"限定|ANIPLEX\+|プレミアムバンダイ|プレバン|TOHO animation STORE|MAPPA SHOWCASE|ショップ限定|受注"


def load_figgy():
    items = []
    for f in sorted(glob.glob(str(ROOT / "data" / "raw" / "figgy_items_*.jsonl"))):
        for line in open(f, encoding="utf-8"):
            r = json.loads(line)
            if "error" not in r:
                items.append(r)
    return items


def yen(s):
    """정가를 '세금 포함(税込)' 금액으로 통일한다.
    Figgy는 대부분 税込지만 오래된 상품 일부가 税抜(세금 별도) → 10%를 더한다
    (일본 소비세 10%, 2019-10 이후. 낙찰가는 구매자가 실제 낸 금액이라 税込과 비교)."""
    m = re.search(r"([\d,]+)\s*円", s or "")
    if not m:
        return ""
    v = int(m.group(1).replace(",", ""))
    if re.search(r"税抜|税別", s):
        v = round(v * 1.10)
    return v


def ymd(s):
    m = re.search(r"(\d{4})年(\d{1,2})月", s or "")
    return f"{m.group(1)}-{int(m.group(2)):02d}" if m else ""


def score(fig, it):
    name, note = it.get("商品名", ""), it.get("備考", "")
    maker_txt = it.get("メーカー", "") + " " + it.get("ブランド", "") + " " + name
    chars = it.get("キャラクター", "")
    s = 0
    if fig["character"] and (fig["character"] in chars or fig["character"] in name):
        s += 4
    else:
        return -1                                  # 캐릭터가 다르면 후보 아님
    if fig["scale"] and fig["scale"] in (note + name):
        s += 3
    elif re.search(r"1/\d", note + name):
        s -= 3                                     # 다른 스케일이 적혀 있으면 감점
    if re.search(MAKER_RE.get(fig["maker"], "^$"), maker_txt):
        s += 3
    if fig["version"]:
        s += 2 if re.search(VER_RE[fig["version"]], name) else -1
    if "再販" in name:
        s -= 0.5                                   # 재판 상품보다 원본 우선
    return s


def main():
    figgy = load_figgy()
    figs = [d for d in csv.DictReader(open(PROC / "scale_figures.csv", encoding="utf-8-sig"))
            if int(d["n_sales"]) >= 5 and d["maker"] != "제조사미상"]
    out = []
    for fig in figs:
        cands = sorted(((score(fig, it), it) for it in figgy if it["ip"] == fig["ip"]),
                       key=lambda x: -x[0])
        cands = [c for c in cands if c[0] >= 0]
        best = cands[0] if cands else (None, {})
        tie = len(cands) > 1 and cands[1][0] == best[0]
        status = "자동일치" if best[0] is not None and best[0] >= 10 and not tie else (
                 "확인필요" if cands else "Figgy없음")
        it = best[1]
        out.append({**fig,
                    "match_status": status, "match_score": best[0] if best[0] is not None else "",
                    "figgy_id": it.get("figgy_id", ""), "figgy_name": it.get("商品名", ""),
                    "figgy_maker": it.get("メーカー", ""), "retail_jpy": yen(it.get("価格")),
                    "retail_raw": it.get("価格", ""),
                    "release_ym": ymd(it.get("発売日")),
                    "limited_hint": "Y" if re.search(LIMITED_RE, it.get("商品名", "") + it.get("備考", "")) else "",
                    "alt_candidates": " ｜ ".join(c[1].get("商品名", "")[:40] for c in cands[1:3])})
    with open(PROC / "scale_figures_matched.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
        w.writeheader()
        w.writerows(out)
    from collections import Counter
    print(Counter(o["match_status"] for o in out))


if __name__ == "__main__":
    main()
