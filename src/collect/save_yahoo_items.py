"""
야후 옥션 검색 결과(Firecrawl alexandria_library_read) 저장기 — 2026-11-28 판
-------------------------------------------------------------------------
Firecrawl 결과가 크면 Claude Code가 tool-results 폴더에 JSON 파일로 저장한다.
이 스크립트는 그 파일들(여러 개 가능)에서 낙찰 기록(items)을 꺼내
data/raw/ 에 CSV 하나로 저장하고, 검색어별 전체 건수(total)는 _meta.csv로 남긴다.

(save_yahoo_dump.py는 bash stdout 형식용. 이건 items를 직접 읽는 형식용)

- 칼럼은 기존 스케일 파일과 같은 13칸 → 정제 단계에서 그대로 합칠 수 있음
- data/raw/ 원본은 덮어쓰지 않는다 → 같은 이름이 있으면 _2, _3 ... 을 붙인다.

사용법:
    python src/collect/save_yahoo_items.py <태그> <파일1> [<파일2> ...]
    예) python src/collect/save_yahoo_items.py prize_p1 C:/.../a.txt C:/.../b.txt
        → data/raw/yahoo_prize_p1_20261128.csv (+ _meta.csv)
"""
import csv
import json
import sys
from datetime import date
from pathlib import Path

COLUMNS = ["query", "auction_id", "end_date", "price_jpy", "condition",
           "bid_count", "watch_count", "is_fleamarket", "title",
           "url", "seller_id", "start_time", "shipping_fee",
           # 판매 중(OPEN) 매물용 추가 칸: 즉시구매가, 종료 예정 시각(전체)
           "buy_now_price", "end_time"]
META_COLUMNS = ["query", "status", "offset", "count", "total", "next_offset",
                "rewritten_query", "avg_price", "min_price", "max_price"]

ROOT = Path(__file__).resolve().parents[2]   # 프로젝트 폴더
RAW = ROOT / "data" / "raw"


def read_calls(path):
    """tool-results 파일 하나에서 검색 호출 결과들을 꺼낸다."""
    d = json.load(open(path, encoding="utf-8"))
    for call in d["data"]["alexandria"]:
        if call.get("data") and "items" in call["data"]:
            yield call["data"]
        else:  # 실패한 호출은 화면에 알려만 준다
            print("⚠ 실패한 호출:", str(call.get("error") or call)[:200])


def to_row(q, it):
    """낙찰 기록 하나 → CSV 한 줄"""
    seller = it.get("seller") or {}
    return [q, it.get("auction_id"), (it.get("end_time") or "")[:10],
            it.get("price"), it.get("condition"), it.get("bid_count"),
            it.get("watch_count"), it.get("is_fleamarket_item"),
            (it.get("title") or "").strip(), it.get("url"),
            seller.get("user_id"), it.get("start_time"), it.get("shipping_fee")]


def safe_name(tag, suffix=""):
    """덮어쓰기 방지: 이미 있으면 번호를 붙인 새 파일 이름을 만든다."""
    base = f"yahoo_{tag}_{date.today():%Y%m%d}"
    p = RAW / f"{base}{suffix}.csv"
    n = 2
    while p.exists():
        p = RAW / f"{base}_{n}{suffix}.csv"
        n += 1
    return p


def read_stdout(path):
    """firecrawl bash(jq)로 뽑은 형식: 한 줄에 JSON 배열 하나.
    ["#META", 검색어, ...] 줄은 검색어별 요약, 나머지 13칸 줄은 낙찰 기록."""
    d = json.load(open(path, encoding="utf-8"))
    rows, metas = [], []
    for call in d["data"]["alexandria"]:
        for line in call["data"].get("stdout", "").splitlines():
            if not line.strip():
                continue
            x = json.loads(line)
            (metas.append(x[1:]) if x and x[0] == "#META" else rows.append(x))
    return rows, metas


def main():
    # 선택: --prefix=X 는 검색어가 X로 시작하는 것만, --not-prefix=X 는 X로 시작하지 않는 것만 저장
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    opts = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--"))
    tag, files = args[0], args[1:]
    rows, metas = [], []
    for f in files:
        d = json.load(open(f, encoding="utf-8"))
        if "stdout" in (d["data"]["alexandria"][0].get("data") or {}):
            r, m = read_stdout(f)   # bash(jq) 형식
            rows += r
            metas += m
            continue
        for dd in read_calls(f):
            q = dd.get("query")
            rows += [to_row(q, it) for it in dd["items"]]
            st = dd.get("statistics") or {}
            metas.append([q, dd.get("status"), dd.get("offset"), dd.get("count"),
                          dd.get("total"), dd.get("next_offset"),
                          dd.get("rewritten_query"), st.get("avg_price"),
                          st.get("min_price"), st.get("max_price")])
    if "prefix" in opts:
        rows = [r for r in rows if str(r[0]).startswith(opts["prefix"])]
        metas = [m for m in metas if str(m[0]).startswith(opts["prefix"])]
    if "not-prefix" in opts:
        rows = [r for r in rows if not str(r[0]).startswith(opts["not-prefix"])]
        metas = [m for m in metas if not str(m[0]).startswith(opts["not-prefix"])]
    # 같은 (검색어, 경매ID)가 두 번 들어온 경우 하나만 남김 (출력을 크게 하려고 두 번 뽑은 때 등)
    seen, uniq = set(), []
    for r in rows:
        if (r[0], r[1]) not in seen:
            seen.add((r[0], r[1]))
            uniq.append(r)
    rows = uniq
    seen, uniq = set(), []
    for m in metas:
        if (m[0], m[2]) not in seen:   # (검색어, offset)
            seen.add((m[0], m[2]))
            uniq.append(m)
    metas = uniq
    RAW.mkdir(parents=True, exist_ok=True)
    out = safe_name(tag)
    with open(out, "w", encoding="utf-8-sig", newline="") as fp:
        w = csv.writer(fp)
        w.writerow(COLUMNS[:len(rows[0])] if rows else COLUMNS[:13])  # 13칸 또는 15칸
        w.writerows(rows)
    meta = out.with_name(out.stem + "_meta.csv")
    with open(meta, "w", encoding="utf-8-sig", newline="") as fp:
        w = csv.writer(fp)
        w.writerow(META_COLUMNS)
        w.writerows(metas)
    print(f"{len(rows)}건 / 검색 {len(metas)}회 저장 → {out.relative_to(ROOT)}")
    for m in metas:   # 검색어별 전체 건수 (다음 페이지가 필요한지 판단용)
        print(f"  total={m[4]:>5}  next={m[5]}  rewritten={m[6]}  {m[0]}")


if __name__ == "__main__":
    main()
