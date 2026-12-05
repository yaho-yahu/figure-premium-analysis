"""
야후 옥션 낙찰 데이터 저장기
---------------------------------
Claude가 Firecrawl(야후 옥션 도구)로 받은 결과는 Claude Code의 tool-results 폴더에
JSON 파일로 저장된다. 이 스크립트는 그 파일에서 낙찰 기록만 꺼내
data/raw/ 에 CSV로 저장한다.

- 입력 파일 형식: Firecrawl bash 명령의 stdout. 한 줄에 하나씩 아래 순서의 JSON 배열
  [검색어, 경매ID, 종료일, 낙찰가(엔), 상태, 입찰수, 관심수, 프리마켓여부, 제목]
- data/raw/ 원본은 덮어쓰지 않는다 → 같은 이름이 있으면 _2, _3 ... 을 붙인다.

사용법:
    python src/collect/save_yahoo_dump.py <tool-results 파일> <태그>
    예) python src/collect/save_yahoo_dump.py C:/.../result.txt scale_p1
        → data/raw/yahoo_scale_p1_20261127.csv
"""
import csv
import json
import sys
from datetime import date
from pathlib import Path

COLUMNS = ["query", "auction_id", "end_date", "price_jpy", "condition",
           "bid_count", "watch_count", "is_fleamarket", "title",
           # 확장 형식(13칸)일 때만 있는 칸
           "url", "seller_id", "start_time", "shipping_fee"]

ROOT = Path(__file__).resolve().parents[2]   # 프로젝트 폴더
RAW = ROOT / "data" / "raw"


def read_rows(path):
    """tool-results 파일에서 낙찰 기록 줄들을 꺼낸다."""
    d = json.load(open(path, encoding="utf-8"))
    rows = []
    for call in d["data"]["alexandria"]:
        stdout = call["data"].get("stdout", "")
        for line in stdout.splitlines():
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def safe_name(tag):
    """덮어쓰기 방지: 이미 있으면 번호를 붙인 새 파일 이름을 만든다."""
    base = f"yahoo_{tag}_{date.today():%Y%m%d}"
    p = RAW / f"{base}.csv"
    n = 2
    while p.exists():
        p = RAW / f"{base}_{n}.csv"
        n += 1
    return p


def main():
    src, tag = sys.argv[1], sys.argv[2]
    rows = read_rows(src)
    out = safe_name(tag)
    RAW.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        ncol = len(rows[0]) if rows else 9   # 9칸(기본) 또는 13칸(확장)
        w.writerow(COLUMNS[:ncol])
        w.writerows(rows)
    print(f"{len(rows)}건 저장 → {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
