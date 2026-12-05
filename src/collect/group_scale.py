"""
스케일 피규어 낙찰 기록 → 피규어별로 묶기
-----------------------------------------
야후 옥션 제목은 판매자가 자유롭게 쓰기 때문에 같은 피규어라도 표기가 제각각이다.
그래서 제목에서 아래 4가지를 읽어 "피규어 열쇠(key)"를 만들고, 열쇠가 같으면 같은 피규어로 본다.
    작품 · 캐릭터 · 제조사(라인) · 스케일(1/7 등) · 버전(극장판, 바니 등)

입력: data/raw/yahoo_*.csv (검색어에 '/'가 들어간 스케일 검색 결과만 사용)
출력:
    data/processed/scale_listings.csv  낙찰 1건 = 1줄 (걸러낸 이유, 피규어 열쇠 포함)
    data/processed/scale_figures.csv   피규어 1개 = 1줄 (낙찰 수, 중앙값 등)

사용법: python src/collect/group_scale.py
"""
import csv
import glob
import re
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "processed"

# 검색어 첫 단어 → 작품 이름(한국어)
IP_NAME = {"呪術廻戦": "주술회전", "鬼滅の刃": "귀멸의 칼날", "チェンソーマン": "체인소 맨"}

# 캐릭터: (대표 이름, 제목에서 찾을 정규식). 위에서부터 먼저 맞는 것을 쓴다.
CHARS = {
    "呪術廻戦": [
        ("五条悟", r"五条|悟"), ("夏油傑", r"夏油|傑"), ("虎杖悠仁", r"虎杖|虎枝|悠仁"),
        ("伏黒甚爾", r"甚爾"), ("伏黒恵", r"伏黒|恵"), ("釘崎野薔薇", r"釘崎|野薔薇"),
        ("七海建人", r"七海|建人"), ("乙骨憂太", r"乙骨|憂太"), ("両面宿儺", r"宿儺"),
        ("狗巻棘", r"狗巻|棘"), ("パンダ", r"パンダ"), ("禪院真希", r"真希"),
        ("東堂葵", r"東堂"), ("脹相", r"脹相"), ("禪院直哉", r"直哉"), ("家入硝子", r"家入|硝子"),
    ],
    "鬼滅の刃": [
        ("竈門炭治郎", r"炭治郎|丹次郎"), ("竈門禰豆子", r"禰.?豆子|ねずこ"), ("我妻善逸", r"善逸"),
        ("嘴平伊之助", r"伊之助"), ("栗花落カナヲ", r"カナヲ"), ("冨岡義勇", r"義勇"),
        ("胡蝶しのぶ", r"しのぶ"), ("煉獄杏寿郎", r"煉獄|杏寿郎"), ("宇髄天元", r"宇髄|天元"),
        ("時透無一郎", r"無一郎"), ("甘露寺蜜璃", r"蜜璃|甘露寺"), ("伊黒小芭内", r"小芭内|伊黒"),
        ("不死川実弥", r"実弥"), ("悲鳴嶼行冥", r"悲鳴嶼|行冥"), ("錆兎", r"錆兎|さびと|SABITO"),
        ("真菰", r"真菰|MAKOMO"), ("鬼舞辻無惨", r"無惨"), ("猗窩座", r"猗窩座"), ("童磨", r"童磨"),
        ("黒死牟", r"黒死牟"), ("堕姫", r"堕姫"), ("妓夫太郎", r"妓夫太郎"), ("胡蝶カナエ", r"カナエ"),
    ],
    "チェンソーマン": [
        ("マキマ", r"マキマ|MAKIMA"), ("レゼ", r"レゼ|Reze"), ("パワー", r"パワー|Power"),
        ("姫野", r"姫野"), ("東山コベニ", r"コベニ"), ("早川アキ", r"早川|アキ"), ("ポチタ", r"ポチタ"),
        ("デンジ", r"デンジ|チェンソーマン\s*(?:1/|フィギュア|$)"),
    ],
}

# 제조사·라인
MAKERS = [
    ("코토부키야 ARTFX J", r"ARTFX|コトブキヤ|KOTOBUKIYA|壽屋"),
    ("eStream 시부야 스크램블", r"SHIBUYA|渋谷スクランブル|eStream|アルファサテライト"),
    ("후류 F:NEX", r"F:NEX|FNEX|F-NEX|フリュー|FuRyu|MAPPA SHOWCASE"),
    ("클레이넬", r"claynel|クレーネル"),
    ("Myethos", r"Myethos|ミセオス"),
    ("ASMUS TOYS", r"ASMUS|アスマス"),
    ("프리잉 B-style", r"FREEing|フリーイング|B-style|B-STYLE|Bスタイル"),
    ("팻 컴퍼니", r"Phat|ファット"),
    ("메가하우스", r"メガハウス|MegaHouse|プレバン"),
    ("쓰리제로 FigZero", r"threezero|three zero|スリーゼロ|フィグゼロ|FigZero|FIGZERO"),
    ("퍼니나이츠", r"FunnyKnights|Funny Knights|ファニーナイツ|アオシマ"),
    ("테니톨", r"TENITOL"),
    ("알터", r"ALTER|アルター"),
    ("세가 S-FIRE", r"S-FIRE|SｰFIRE|エスファイア|SEGA|セガ"),
    ("AMAKUNI(호비재팬)", r"AMAKUNI|アマクニ|ホビージャパン|あみあみ×"),
    ("디자인코코", r"DesignCOCO|デザインココ|Design COCO"),
    ("벨파인", r"BellFine|ベルファイン"),
    ("프라임1", r"Prime ?1|プライム1|プライムワン"),
    ("굿스마일", r"グッドスマイル|グッスマ|GOOD SMILE"),
    ("아니플렉스", r"アニプレックス|ANIPLEX|Aniplex"),   # 판매처로도 자주 적혀서 맨 뒤
]

# 버전 (같은 캐릭터·제조사라도 다른 상품)
VERSIONS = [
    # 위에서부터 먼저 맞는 것 하나만 쓴다 → 구체적인 것을 앞에
    ("玖ノ型", r"玖ノ型|奥義"), ("爆血", r"爆血"), ("生生流転", r"生生流転"),
    ("懐玉・玉折", r"懐玉|玉折"), ("渋谷事変", r"渋谷事変"), ("死滅回游", r"死滅"),
    ("無限列車", r"無限列車"), ("遊郭", r"遊郭"), ("刀鍛冶", r"刀鍛冶"),
    ("バニー", r"バニー|bunny|Bunny"), ("完全版", r"完全版"), ("DX", r"DX|ＤＸ|デラックス"),
    ("私服", r"私服"), ("メイド", r"メイド"),
    ("劇場版", r"劇場版|0\s*Ver|レゼ篇"),   # 주술=0, 귀멸=무한열차, 체인소맨=레제편
]

# 분석에서 뺄 매물
EXCLUDE = [
    ("묶음판매", r"まとめ|セット|詰め合わせ|大量|\d+点|\d+体|他$| 他 "),
    ("개러지킷·해외비공식", r"ガレージキット|ガレキ|GK|スタチュー|[Ss]tudio|海外|規制前|改修"),
    ("정크·부품", r"ジャンク|パーツ|欠品|本体のみ|箱なし|難あり"),
    ("경품·쿠지", r"プライズ|一番くじ|くじ|ラッキーくじ"),
    ("넨도·소형", r"ねんどろいど|ちょこのっこ|ぬーどるストッパー|ひっかけ|るかっぷ|ドール"),
]


def first(rules, text, default=""):
    for name, pat in rules:
        if re.search(pat, text):
            return name
    return default


def scale_of(title):
    m = re.search(r"1\s*/\s*([4678])", title)
    return f"1/{m.group(1)}" if m else ""


def load():
    """data/raw의 야후 CSV를 모두 읽어 스케일 검색 결과만, 경매ID 기준 중복 없이."""
    rows = {}
    for f in sorted(glob.glob(str(ROOT / "data" / "raw" / "yahoo_*.csv"))):
        for r in csv.DictReader(open(f, encoding="utf-8-sig")):
            if "/" in r["query"]:
                rows[r["auction_id"]] = r
    return list(rows.values())


def main():
    listings = []
    for r in load():
        ip = r["query"].split()[0]
        t = r["title"]
        why = first(EXCLUDE, t)
        ch = first(CHARS[ip], t)
        mk = first(MAKERS, t, "제조사미상")
        sc = scale_of(t)
        ver = first(VERSIONS, t)
        if not why and not ch:
            why = "캐릭터미상"
        if not why and not sc:
            why = "스케일미상"
        key = "|".join([IP_NAME[ip], ch, mk, sc, ver]) if not why else ""
        listings.append({**{k: r[k] for k in ["auction_id", "end_date", "price_jpy", "condition",
                                              "bid_count", "watch_count", "is_fleamarket", "title"]},
                         "ip": IP_NAME[ip], "character": ch, "maker": mk, "scale": sc,
                         "version": ver, "exclude_reason": why, "figure_key": key})

    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "scale_listings.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(listings[0].keys()))
        w.writeheader()
        w.writerows(listings)

    # 피규어별 요약
    groups = {}
    for x in listings:
        if x["figure_key"]:
            groups.setdefault(x["figure_key"], []).append(x)
    figs = []
    for key, xs in groups.items():
        prices = [int(x["price_jpy"]) for x in xs]
        new = [int(x["price_jpy"]) for x in xs if x["condition"] == "NEW"]
        ip, ch, mk, sc, ver = key.split("|")
        figs.append({"figure_key": key, "ip": ip, "character": ch, "maker": mk, "scale": sc,
                     "version": ver, "n_sales": len(xs), "median_jpy": int(statistics.median(prices)),
                     "median_new_jpy": int(statistics.median(new)) if new else "",
                     "min_jpy": min(prices), "max_jpy": max(prices),
                     "first_sale": min(x["end_date"] for x in xs), "last_sale": max(x["end_date"] for x in xs),
                     "example_title": xs[0]["title"]})
    figs.sort(key=lambda d: (-d["n_sales"], d["figure_key"]))
    with open(OUT / "scale_figures.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(figs[0].keys()))
        w.writeheader()
        w.writerows(figs)

    # 화면 요약
    from collections import Counter
    print("낙찰 기록:", len(listings), "| 뺀 이유:", dict(Counter(x["exclude_reason"] for x in listings if x["exclude_reason"])))
    print("피규어(열쇠) 수:", len(figs), "| 5건 이상:", sum(1 for d in figs if d["n_sales"] >= 5))
    print("제조사미상 비율:", round(sum(1 for x in listings if x["maker"] == "제조사미상" and x["figure_key"]) /
                                max(1, sum(1 for x in listings if x["figure_key"])), 2))
    for ip in IP_NAME.values():
        print(f"  {ip}: 5건 이상 {sum(1 for d in figs if d['ip'] == ip and d['n_sales'] >= 5)}개")


if __name__ == "__main__":
    main()
