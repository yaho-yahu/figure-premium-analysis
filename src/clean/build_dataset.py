"""
정제: 야후 옥션 낙찰 기록 + 상품 정보 → 분석용 표 (피규어 1개 = 1줄)
=====================================================================
노트북 notebooks/01_clean.ipynb 가 이 파일의 함수를 순서대로 불러서 쓴다.
(코드를 한 곳에 두면 노트북이 짧아지고, 다시 돌리기 쉬움)

결과 (data/processed/)
- listings_sold.csv : 낙찰 1건 = 1줄. 유형·피규어ID·뺀 이유(exclude_reason) 포함
- listings_ask.csv  : 판매 중 호가 1건 = 1줄 (같은 규칙으로 정제)
- figures.csv       : 피규어 1개 = 1줄. 기준가·낙찰 중앙값·프리미엄율 등 → EDA·검정에 사용

프리미엄율 = 낙찰가 중앙값 ÷ 기준가 − 1
- 스케일·넨도로이드: 기준가 = 정가(세금 포함)
- 크레인 경품: 기준가 = 3,000엔 = 경품 하나를 뽑는 데 드는 평균 비용 추정
  (경품 원가 약 900엔(800~1,000엔) ÷ 오락실 원가율 약 30%(25~35%), 12/11 변경. 이전: 경품 소매가 상한 1,000엔)
- 쿠지: 기준가 = 1회 가격 × 1로트 매수 ÷ 그 상 개수 (그 상 하나를 뽑을 때까지 평균 비용)
"""
import csv
import glob
import json
import re
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW, PROC, MANUAL = ROOT / "data/raw", ROOT / "data/processed", ROOT / "data/manual"
sys.path.insert(0, str(ROOT / "src/collect"))
import group_scale as gs          # 11/27에 만든 제목 읽기 규칙(캐릭터·제조사·버전·제외어) 재사용
import match_figgy as mf          # Figgy 정가 자동 매칭 규칙 재사용

# 크레인 경품 기준가: 손님이 경품 1개를 얻는 데 평균적으로 쓰는 돈(추정)
# = 경품 원가 약 900엔 ÷ 원가율 약 30% (업계 해설: 원가율 25~35%) → 범위 약 2,300~4,000엔
CRANE_BASE = 3000

REF_MONTH = "2026-11"             # '발매 후 경과 개월' 계산 기준 (낙찰 기록 마지막 달)
MIN_SALES = 5                     # 피규어당 낙찰 5건 이상만 분석


# ---------------------------------------------------------------- 공통 도구
def read_csv(p):
    return list(csv.DictReader(open(p, encoding="utf-8-sig")))


def write_csv(p, rows):
    p.parent.mkdir(parents=True, exist_ok=True)
    cols = []
    for r in rows:                      # 모든 줄의 칼럼을 순서대로 모음
        cols += [k for k in r if k not in cols]
    with open(p, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)


def raw_files(kind):
    """kind='sold' → 낙찰(CLOSED) 파일, 'ask' → 판매 중(OPEN) 파일"""
    fs = [f for f in sorted(glob.glob(str(RAW / "yahoo_*.csv"))) if not f.endswith("_meta.csv")]
    is_open = lambda f: Path(f).name.startswith("yahoo_open_")
    return [f for f in fs if is_open(f) == (kind == "ask")]


def base_query(q):
    """검색어에서 제외 키워드(' -まとめ' 등)를 뗀 앞부분"""
    return q.split(" -")[0].strip()


def months_between(ym, ref=REF_MONTH):
    if not ym or not re.match(r"\d{4}-\d{2}", ym):
        return ""
    y, m = map(int, ym[:7].split("-"))
    ry, rm = map(int, ref.split("-"))
    return (ry - y) * 12 + (rm - m)


def median_int(xs):
    return int(statistics.median(xs)) if xs else ""


# ---------------------------------------------------------------- 1. 스케일
SCALE_ALIAS = {   # 사용자가 "같은 상품"이라고 확인한 열쇠 → 하나로 합침 (scale_check.csv user_note)
    "귀멸의 칼날|煉獄杏寿郎|아니플렉스|1/8|": "귀멸의 칼날|煉獄杏寿郎|아니플렉스|1/8|無限列車",
    "체인소 맨|ポチタ|eStream 시부야 스크램블|1/7|": "체인소 맨|デンジ|eStream 시부야 스크램블|1/7|",
    "주술회전|五条悟|디자인코코|1/7|": "주술회전|五条悟|디자인코코|1/7|渋谷事変",
}


def is_scale_query(q, fname):
    b = base_query(q)
    if "scale_name" in fname or "scale_extra" in fname:
        return True
    return "/" in b and "くじ" not in b and "プライズ" not in b


def load_scale(kind="sold"):
    rows = {}
    for f in raw_files(kind):
        for r in read_csv(f):
            if is_scale_query(r["query"], Path(f).name):
                rows[r["auction_id"]] = r          # 같은 경매가 여러 검색어에 걸려도 1번만
    return list(rows.values())


def parse_scale(rows):
    """제목 → 캐릭터·제조사·스케일·버전 → 피규어 열쇠. 뺄 매물은 exclude_reason에 이유"""
    out = []
    for r in rows:
        ip = r["query"].split()[0]
        t = r["title"]
        why = gs.first(gs.EXCLUDE, t)
        x = {"auction_id": r["auction_id"], "end_date": r["end_date"], "price_jpy": int(r["price_jpy"]),
             "condition": r["condition"], "bid_count": r["bid_count"], "title": t, "type": "scale",
             "ip": gs.IP_NAME[ip], "character": gs.first(gs.CHARS[ip], t),
             "maker": gs.first(gs.MAKERS, t, "제조사미상"), "scale": gs.scale_of(t),
             "version": gs.first(gs.VERSIONS, t), "exclude_reason": why}
        if not why and not x["character"]:
            x["exclude_reason"] = "캐릭터미상"
        if not why and x["maker"] == "제조사미상":
            x["exclude_reason"] = "제조사미상"
        out.append(x)
    # 스케일이 제목에 없으면: 같은 작품·캐릭터·제조사·버전의 스케일이 하나뿐일 때 그 값으로 채움
    known = defaultdict(set)
    for x in out:
        if x["scale"]:
            known[(x["ip"], x["character"], x["maker"], x["version"])].add(x["scale"])
    for x in out:
        if not x["scale"]:
            s = known.get((x["ip"], x["character"], x["maker"], x["version"]), set())
            if len(s) == 1:
                x["scale"], x["scale_inferred"] = next(iter(s)), "Y"
            elif not x["exclude_reason"]:
                x["exclude_reason"] = "스케일미상"
        key = "|".join([x["ip"], x["character"], x["maker"], x["scale"], x["version"]])
        x["figure_id"] = SCALE_ALIAS.get(key, key) if not x["exclude_reason"] else ""
    return out


def drop_price_outliers(listings, key="figure_id", lo=0.2, hi=5.0):
    """피규어별 중앙값의 0.2배 미만·5배 초과 낙찰은 '가격이상치'로 뺌
    (부품만·다른 상품이 섞인 매물일 가능성이 높음)"""
    groups = defaultdict(list)
    for x in listings:
        if x[key] and not x["exclude_reason"]:
            groups[x[key]].append(x["price_jpy"])
    med = {k: statistics.median(v) for k, v in groups.items()}
    for x in listings:
        if x[key] and not x["exclude_reason"]:
            m = med[x[key]]
            if x["price_jpy"] < m * lo or x["price_jpy"] > m * hi:
                x["exclude_reason"] = "가격이상치"
    return listings


def summarize(listings, key="figure_id"):
    """피규어별 낙찰 수·중앙값·미개봉 중앙값·기간"""
    g = defaultdict(list)
    for x in listings:
        if x[key] and not x["exclude_reason"]:
            g[x[key]].append(x)
    out = {}
    for k, xs in g.items():
        p = [x["price_jpy"] for x in xs]
        new = [x["price_jpy"] for x in xs if x["condition"] == "NEW"]
        out[k] = {"n_sales": len(xs), "median_jpy": median_int(p), "median_new_jpy": median_int(new),
                  "n_new": len(new), "first_sale": min(x["end_date"] for x in xs),
                  "last_sale": max(x["end_date"] for x in xs), "example_title": xs[0]["title"]}
    return out


def scale_figures(sold_listings):
    """스케일 피규어 표: 사용자 확인 시트(42개) 우선, 나머지는 Figgy 자동 매칭"""
    stats = summarize(sold_listings)
    check = {r["figure_key"]: r for r in read_csv(MANUAL / "scale_check.csv")}
    check = {SCALE_ALIAS.get(k, k): v for k, v in check.items()}
    figgy = mf.load_figgy()
    figs = []
    for key, s in stats.items():
        if s["n_sales"] < MIN_SALES:
            continue
        ip, ch, mk, sc, ver = key.split("|")
        f = {"figure_id": key, "type": "scale", "ip": ip, "character": ch, "maker": mk,
             "scale": sc, "version": ver, "name": s["example_title"], **s}
        if key in check:                                   # 사용자가 figurememo로 확인한 값
            c = check[key]
            f.update(base_jpy=int(c["retail_jpy"]), base_kind="정가", release_ym=c["release_ym"],
                     is_limited=c["is_limited"], info_source="사용자 확인(figurememo)",
                     name=c["figgy_name"] or s["example_title"])
        else:                                              # 새 피규어 → Figgy 자동 매칭
            fig = {"ip": ip, "character": ch, "maker": mk, "scale": sc, "version": ver}
            cands = sorted(((mf.score(fig, it), it) for it in figgy if it["ip"] == ip), key=lambda z: -z[0])
            cands = [c for c in cands if c[0] >= 0]
            ok = cands and cands[0][0] >= 10 and not (len(cands) > 1 and cands[1][0] == cands[0][0])
            if ok and mf.yen(cands[0][1].get("価格")):
                it = cands[0][1]
                f.update(base_jpy=mf.yen(it.get("価格")), base_kind="정가", release_ym=mf.ymd(it.get("発売日")),
                         is_limited="Y" if re.search(mf.LIMITED_RE, it.get("商品名", "") + it.get("備考", "")) else "N",
                         info_source="Figgy 자동매칭(미확인)", name=it.get("商品名", ""))
            else:
                f.update(base_jpy="", base_kind="정가", info_source="정가 없음(분석 제외)")
        figs.append(f)
    return figs


# ---------------------------------------------------------------- 2. 경품(크레인·쿠지)
RETRY_ALIAS = {   # 결과가 적어서 넓혀 다시 검색한 검색어 → 원래 후보 검색어
    "VIBRATION STARS 伊之助": "鬼滅の刃 VIBRATION STARS 嘴平伊之助",
    "VIBRATION STARS PLUS 禰豆子": "鬼滅の刃 VIBRATION STARS PLUS 竈門禰豆子",
    "MAXIMATIC 蜜璃": "鬼滅の刃 MAXIMATIC 甘露寺蜜璃",
    "GLITTER GLAMOURS マキマ": "チェンソーマン GLITTER&GLAMOURS マキマ",
}
PRIZE_EXCLUDE = [   # 경품 매물에서 뺄 것 (위에서부터 먼저 맞는 이유 하나)
    ("묶음판매", r"まとめ|セット|詰め合わせ|大量|\d+点|[2-9]体|\d{2,}体|[2-9]種|\d{2,}種|他$| 他 |各\d|\d+個"),
    ("정크·개조", r"ジャンク|リペイント|彩色|改造|カスタム|欠品|破損|台座のみ|箱のみ|空箱|パーツのみ"),
    ("다른 상품", r"ビジュアルボード|アクリル|タオル|ポスター|クリアファイル|ラバー|缶バッジ|ちょこのっこ|ぬいぐるみ"),
]
SERIES_NUM = "壱弐参肆伍"


def load_prize_queries():
    q = {}
    for r in read_csv(ROOT / "src/collect/prize_queries.csv"):
        tier = ""
        m = re.search(r"([A-Z])賞|ラストワン", r["query"])
        if r["type"] == "쿠지" and m:
            tier = "ラストワン賞" if "ラストワン" in m.group(0) else m.group(0)
        q[r["query"]] = {**r, "tier": tier}
    return q


def prize_filter(t, cand):
    """경품 매물 한 건이 후보 상품과 맞는지 → 안 맞으면 뺀 이유"""
    why = gs.first(PRIZE_EXCLUDE, t)
    if why:
        return why
    name = cand["name"]
    if cand["type"] == "크레인":
        if re.search(r"一番くじ|くじ", t):
            return "다른 상품(쿠지)"
        # 같은 라인의 다른 버전: 후보 이름에 없는 'ver'·로마숫자(Ⅱ,Ⅲ)·THE 가 제목에 있으면 다른 상품
        if re.search(r"ver", t, re.I) and not re.search(r"ver", name, re.I):
            return "다른 버전"
        nums = set(re.findall(r"Ⅱ|Ⅲ|Ⅳ|\bII\b|\bIII\b|\bIV\b", t))
        if nums and not re.search(r"Ⅱ|Ⅲ|Ⅳ|\bII\b|\bIII\b", name):
            return "다른 버전"
        if re.search(r"\bTHE\b", t) and "THE" not in name:
            return "다른 버전"
    else:   # 쿠지
        tiers = set(re.findall(r"([A-Z])賞", t)) | ({"LO"} if "ラストワン" in t else set())
        mine = {"LO"} if cand["tier"] == "ラストワン賞" else {cand["tier"][0]}
        if tiers - mine:
            return "다른 상 섞임"
        tn = set(c for c in t if c in SERIES_NUM)
        nn = set(c for c in name if c in SERIES_NUM)
        if tn and nn and not tn <= nn:
            return "다른 회차"
        if "第2弾" in name and "第2弾" not in t and "2弾" not in t:
            return "다른 회차"
        if "第2弾" not in name and re.search(r"第?2弾", t):
            return "다른 회차"
    return ""


def load_prize(kind="sold"):
    pq = load_prize_queries()
    out, seen = [], set()
    for f in raw_files(kind):
        for r in read_csv(f):
            b = RETRY_ALIAS.get(base_query(r["query"]), base_query(r["query"]))
            if b not in pq:
                continue
            c = pq[b]
            fid = f"{c['source_id']}|{c['tier']}" if c["type"] == "쿠지" else c["source_id"]
            if (fid, r["auction_id"]) in seen:
                continue
            seen.add((fid, r["auction_id"]))
            x = {"auction_id": r["auction_id"], "end_date": r["end_date"], "price_jpy": int(r["price_jpy"]),
                 "condition": r["condition"], "bid_count": r["bid_count"], "title": r["title"],
                 "type": "crane" if c["type"] == "크레인" else "kuji", "ip": c["ip"],
                 "figure_id": fid, "exclude_reason": prize_filter(r["title"], c)}
            if kind == "ask":
                x["buy_now_price"] = r.get("buy_now_price", "")
            out.append(x)
    return out


def char_of(ip, text):
    jp = {"주술회전": "呪術廻戦", "귀멸의 칼날": "鬼滅の刃", "체인소 맨": "チェンソーマン"}[ip]
    extra = [("祈本里香", r"里香|リカ"), ("髙羽史彦", r"髙羽|高羽"), ("魔虚羅", r"魔虚羅"), ("真人", r"真人"),
             ("ボム", r"ボム"), ("天使の悪魔", r"天使"), ("チェンソーマン", r"チェンソーマン|ビーム")]
    # 작품명(첫 번째)과 'レゼ篇' 같은 편 이름을 먼저 지워야 캐릭터 'レゼ'로 잘못 읽지 않음
    head = text.replace(jp, "", 1).replace("レゼ篇", "")
    return gs.first(extra + gs.CHARS[jp], head)   # 경품 전용 이름(チェンソーマン 등)을 먼저 확인


def prize_figures(sold_listings):
    pq = load_prize_queries()
    lots = {(r["slug"], r["prize"]): r for r in read_csv(MANUAL / "kuji_lot.csv")}
    stats = summarize(sold_listings)
    figs = []
    for c in pq.values():
        fid = f"{c['source_id']}|{c['tier']}" if c["type"] == "쿠지" else c["source_id"]
        s = stats.get(fid)
        if not s or s["n_sales"] < MIN_SALES:
            continue
        cand = next(r for r in read_csv(MANUAL / "prize_candidates.csv")
                    if r["source_id"] == c["source_id"] and r["name"] == c["name"])
        f = {"figure_id": fid, "type": "crane" if c["type"] == "크레인" else "kuji", "ip": c["ip"],
             "character": char_of(c["ip"], c["query"]) or char_of(c["ip"], c["name"]), "maker": "반다이 스피리츠", "name": c["name"],
             "release_ym": cand["release"], "is_limited": "", **s}
        if f["type"] == "crane":
            f.update(base_jpy=CRANE_BASE, base_kind="크레인 평균 획득 비용 추정 3,000엔", info_source="반다이 경품 공식(bsp-prize)")
        else:
            lot = lots.get((c["source_id"], c["tier"]), {})
            f.update(kuji_tier=c["tier"], draw_price_jpy=int(cand["price_or_draw_jpy"]),
                     lot_size=lot.get("lot_size", ""), prize_count=lot.get("prize_count", ""),
                     base_jpy=int(lot["base_jpy"]) if lot.get("base_jpy") else "",
                     base_kind="쿠지 기댓값(1회가×로트÷개수)",
                     info_source="쿠지 로트 구성: " + (lot.get("source", "") or "미확인"))
        figs.append(f)
    return figs


# ---------------------------------------------------------------- 3. 넨도로이드
def nendo_figures():
    f = sorted(glob.glob(str(RAW / "valuealmanac_*.csv")))[-1]
    figs = []
    for r in read_csv(f):
        if r["line"] != "Nendoroid" or not r["n_sales"] or int(r["n_sales"]) < MIN_SALES:
            continue
        figs.append({"figure_id": r["sku"], "type": "nendoroid", "ip": r["ip"],
                     "character": r["name_jp"].split("：")[0].split(" ")[0], "maker": r["maker"],
                     "name": r["name_en"], "release_ym": r["release_ym"], "base_jpy": int(r["retail_jpy"]),
                     "base_kind": "정가", "is_limited": "", "n_sales": int(r["n_sales"]),
                     "median_jpy": int(r["median_jpy"]), "median_new_jpy": r["median_sealed_jpy"],
                     "n_new": r["n_sealed"], "first_sale": r["first_sale"], "last_sale": r["last_sale"],
                     "info_source": "ValueAlmanac " + r["url"]})
    return figs


# ---------------------------------------------------------------- 4. 합치기
def anime_points():
    """작품별 '애니 시점'(TV=종영일, 극장판=개봉+1개월) 목록, 월(YYYY-MM) 단위"""
    pts = defaultdict(list)
    for r in read_csv(MANUAL / "anime_timeline.csv"):
        if r["use"] == "Y":
            pts[r["ip"]].append(r["anime_point"][:7])
    return {k: sorted(v) for k, v in pts.items()}


def anime_vars(ip, release_ym, pts):
    """상품 발매월 기준
    - anime_after_release: 발매 '후'(발매월보다 늦게) 나온 새 애니 시점 수 (데이터 끝 2026-11까지)
    - months_after_last_anime: 발매 직전 애니 시점에서 몇 개월 뒤에 발매됐나 (방영 직후 붐을 탔나)
    같은 달은 '애니와 함께 나온 상품'으로 보고 직전 시점에 포함"""
    ym = (release_ym or "")[:7]
    if not re.match(r"\d{4}-\d{2}$", ym):
        return "", "", ""
    p = pts.get(ip, [])
    after = [x for x in p if ym < x <= REF_MONTH]
    before = [x for x in p if x <= ym]
    lag = months_between(before[-1], ym) if before else ""
    return len(after), "Y" if after else "N", lag


def add_common(figs, ask_stats):
    pop = {(r["ip"], r["character_ja"]): r for r in read_csv(MANUAL / "character_popularity.csv")}
    pts = anime_points()
    for f in figs:
        n_after, yn, lag = anime_vars(f["ip"], f.get("release_ym", ""), pts)
        f["n_anime_after_release"], f["anime_after_release"], f["months_after_last_anime"] = n_after, yn, lag
        b, m = f.get("base_jpy"), f.get("median_jpy")
        f["premium_rate"] = round(m / b - 1, 4) if b and m else ""
        if f["type"] == "kuji" and m:
            f["ratio_to_draw"] = round(m / f["draw_price_jpy"], 2)     # 1회 가격의 몇 배에 팔리나
        f["months_since_release"] = months_between(f.get("release_ym", ""))
        p = pop.get((f["ip"], f["character"]))
        f["char_pixiv"] = p["pixiv_all_ages_count"] if p else ""
        a = ask_stats.get(f["figure_id"])
        f["ask_n"], f["ask_median_jpy"] = (a["n_sales"], a["median_jpy"]) if a else (0, "")
    return figs


def build(verbose=True):
    """전체 정제 실행 → 파일 3개 저장, 요약 반환"""
    sold_scale = drop_price_outliers(parse_scale(load_scale("sold")))
    sold_prize = drop_price_outliers(load_prize("sold"))
    ask_scale = parse_scale(load_scale("ask"))
    ask_prize = load_prize("ask")
    sold = sold_scale + sold_prize
    ask = ask_scale + ask_prize
    figs = scale_figures(sold_scale) + prize_figures(sold_prize) + nendo_figures()
    figs = add_common(figs, summarize(ask))
    order = {"scale": 0, "nendoroid": 1, "crane": 2, "kuji": 3}
    figs.sort(key=lambda f: (order[f["type"]], f["ip"], -f["n_sales"]))
    write_csv(PROC / "listings_sold.csv", sold)
    write_csv(PROC / "listings_ask.csv", ask)
    write_csv(PROC / "figures.csv", figs)
    if verbose:
        print("낙찰 기록:", len(sold), "| 사용:", sum(1 for x in sold if not x["exclude_reason"]))
        print("뺀 이유:", Counter(x["exclude_reason"] for x in sold if x["exclude_reason"]).most_common())
        print("호가 기록:", len(ask), "| 사용:", sum(1 for x in ask if not x["exclude_reason"] and x["figure_id"]))
        t = Counter(f["type"] for f in figs)
        tb = Counter(f["type"] for f in figs if f["premium_rate"] != "")
        print("피규어(낙찰 5건 이상):", dict(t), "| 프리미엄율 계산 가능:", dict(tb))
    return sold, ask, figs


if __name__ == "__main__":
    build()
