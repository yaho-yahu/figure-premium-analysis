"""
반다이 스피리츠 경품(バンプレスト) 공식 사이트 bsp-prize.jp 목록 수집
------------------------------------------------------------------
작품 페이지(title/IPxxxx)의 상품 카드에서 상품명과 등장 시기만 읽는다.
(robots.txt 없음 = 제한 없음. 요청 사이 2초 쉼. 글·사진은 저장하지 않음)

결과: data/raw/bsp_prize_<날짜>.csv  (item_id, ip, name, appear_text, appear_date)
사용법: python src/collect/bsp_prize_scrape.py
"""
import csv
import html
import re
import time
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/130 (student research)"}
TITLES = {"IP00002080": "주술회전", "IP00002034": "귀멸의 칼날", "IP00004957": "체인소 맨"}


def get(url):
    time.sleep(2)
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30).read().decode("utf-8", "ignore")


def cards(page_html):
    for iid, body in re.findall(r'href="/item/(\d+)/"(.*?)</a>', page_html, re.S):
        text = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", body))).strip().lstrip("> ").strip()
        m = re.search(r"(\d{4})年(\d{1,2})月(?:(\d{1,2})日)?", text)
        name = re.split(r"\d{4}年", text)[0].strip()
        d = f"{m.group(1)}-{int(m.group(2)):02d}-{int(m.group(3) or 1):02d}" if m else ""
        yield iid, name, text[len(name):].strip(), d


def main():
    rows, seen = [], set()
    for tid, ip in TITLES.items():
        page = 1
        while True:
            url = f"https://bsp-prize.jp/search/?ref=title&title={tid}" + (f"&page={page}" if page > 1 else "")
            new = [c for c in cards(get(url)) if c[0] not in seen]
            if not new:
                break
            for iid, name, appear, d in new:
                seen.add(iid)
                rows.append({"item_id": iid, "ip": ip, "name": name, "appear_text": appear, "appear_date": d})
            page += 1
        print(ip, sum(1 for r in rows if r["ip"] == ip), "건", flush=True)
    out = RAW / f"bsp_prize_{date.today():%Y%m%d}.csv"
    n = 2
    while out.exists():
        out = RAW / f"bsp_prize_{date.today():%Y%m%d}_{n}.csv"
        n += 1
    with open(out, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["item_id", "ip", "name", "appear_text", "appear_date"])
        w.writeheader()
        w.writerows(rows)
    print("저장:", out.relative_to(ROOT))


if __name__ == "__main__":
    main()
