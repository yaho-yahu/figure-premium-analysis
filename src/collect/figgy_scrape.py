"""
Figgy(figgy.jp) 피규어 상품 정보 수집
--------------------------------------
귀멸·주술·체인소맨 작품 페이지에서 피규어 목록을 모은 뒤, 상품 페이지마다
「フィギュア詳細情報」 표(상품명·제조사·작품·캐릭터·비고(스케일)·가격·발매일)를 읽는다.

- robots.txt: 모두 허용 / 이용약관: 자동 접속 금지 조항 없음(글·사진 무단 복제만 금지)
  → 사실 정보(가격·날짜 등)만 저장하고, 글·사진은 저장하지 않는다.
- 서버에 부담을 주지 않도록 요청 사이 2초씩 쉰다.
- 결과: data/raw/figgy_items_<날짜>.jsonl (있으면 _2, _3 ... 새 파일)

사용법: python src/collect/figgy_scrape.py
"""
import html
import json
import re
import time
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
BASE = "https://www.figgy.jp"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/130 (student research)"}
WAIT = 2.0

# Figgy 작품 페이지 주소 끝부분 → 작품 이름
WORKS = {"jujutsu-kaisen": "주술회전", "鬼滅の刃": "귀멸의 칼날", "チェンソーマン": "체인소 맨"}


def get(url):
    time.sleep(WAIT)
    req = urllib.request.Request(url, headers=UA)
    return urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "ignore")


def clean(s):
    s = re.sub(r"<br\s*/?>", " / ", s)
    s = re.sub(r"<[^>]+>", " ", s)
    return re.sub(r"\s+", " ", html.unescape(s)).strip()


def item_ids(slug):
    """작품 페이지를 1쪽부터 넘기며 상품 ID를 모은다 (새 ID가 안 나오면 멈춤)."""
    ids, page = [], 1
    while True:
        url = f"{BASE}/figure/product/{urllib.parse.quote(slug)}/" + (f"?page={page}" if page > 1 else "")
        found = re.findall(r'href="/figure/(\d{12})/"', get(url))
        new = [i for i in dict.fromkeys(found) if i not in ids]
        if not new:
            return ids
        ids += new
        page += 1


def parse_item(fid):
    t = get(f"{BASE}/figure/{fid}/")
    table = re.search(r'<table class="c-figure-data">(.*?)</table>', t, re.S)
    info = {"figgy_id": fid, "url": f"{BASE}/figure/{fid}/"}
    if table:
        for th, td in re.findall(r"<th>(.*?)</th>\s*<td>(.*?)</td>", table.group(1), re.S):
            info[clean(th)] = clean(td)
    return info


def out_path():
    base = f"figgy_items_{date.today():%Y%m%d}"
    p, n = RAW / f"{base}.jsonl", 2
    while p.exists():
        p, n = RAW / f"{base}_{n}.jsonl", n + 1
    return p


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    out = out_path()
    with open(out, "w", encoding="utf-8") as f:
        for slug, ip in WORKS.items():
            ids = item_ids(slug)
            print(f"{ip}: 상품 {len(ids)}개", flush=True)
            for k, fid in enumerate(ids, 1):
                try:
                    rec = parse_item(fid)
                except Exception as e:          # 한 페이지 실패해도 계속
                    rec = {"figgy_id": fid, "error": str(e)}
                rec["ip"] = ip
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
                f.flush()
                if k % 25 == 0:
                    print(f"  {ip} {k}/{len(ids)}", flush=True)
    print("저장:", out.relative_to(ROOT))


if __name__ == "__main__":
    main()
