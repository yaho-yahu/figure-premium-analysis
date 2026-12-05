"""
이치방쿠지 공식(1kuji.com) 귀주톱 쿠지 목록 + 상 구성 수집
--------------------------------------------------------
월별 발매 목록(2024-01 ~ 2026-11)에서 귀멸·주술·체인소맨 쿠지를 찾고,
각 쿠지 페이지에서 1회 가격과 상(A賞, B賞 ... ラストワン賞) 이름, 당첨 수(있으면)를 읽는다.
(robots.txt 일반 허용. 소량·요청 사이 2초. 글·사진은 저장하지 않음)

결과: data/raw/kuji_<날짜>.csv  (쿠지 1개의 상 1개 = 1줄)
사용법: python src/collect/kuji_scrape.py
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
IP_RE = {"주술회전": r"呪術廻戦", "귀멸의 칼날": r"鬼滅の刃", "체인소 맨": r"チェンソーマン"}


def get(url):
    time.sleep(2)
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30).read().decode("utf-8", "ignore")


def text(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def month_products(y, m):
    t = get(f"https://1kuji.com/products?sale_month={m}&sale_year={y}")
    out = {}
    for slug, body in re.findall(r'href="/products/([^"?#/]+)"(.*?)</a>', t, re.S):
        title = text(body)
        if title:
            out[slug] = title
    return out


def prizes(slug):
    t = get(f"https://1kuji.com/products/{slug}")
    x = text(re.sub(r"<script.*?</script>|<style.*?</style>", "", t, flags=re.S))
    title = text(re.search(r"<title>(.*?)</title>", t, re.S).group(1)).split("｜")[0]
    price = re.search(r"1回([\d,]+)円", x)
    rows = []
    # 「A賞 상품명 ... □当選数：50個」 같은 패턴을 상 단위로 자른다
    for m in re.finditer(r"((?:[A-Z]|ラストワン|ダブルチャンス)賞)\s*(.*?)(?=(?:[A-Z]|ラストワン|ダブルチャンス)賞|$)", x):
        seg = m.group(2)
        n = re.search(r"当選数[：:]\s*([\d,]+)", seg)
        kinds = re.search(r"全\s*(\d+)\s*種", seg)
        rows.append({"slug": slug, "kuji_title": title, "price_jpy": price.group(1).replace(",", "") if price else "",
                     "prize": m.group(1), "prize_name": seg[:60].strip(),
                     "winners": n.group(1).replace(",", "") if n else "", "kinds": kinds.group(1) if kinds else ""})
    return rows


def main():
    found = {}
    y, m = 2024, 1
    while (y, m) <= (2026, 11):
        for slug, title in month_products(y, m).items():
            for ip, pat in IP_RE.items():
                if re.search(pat, title):
                    found[slug] = (ip, title, f"{y}-{m:02d}")
        m += 1
        if m == 13:
            y, m = y + 1, 1
    print("귀주톱 쿠지", len(found), "개", flush=True)
    rows = []
    for slug, (ip, title, ym) in found.items():
        for r in prizes(slug):
            rows.append({"ip": ip, "sale_ym": ym, **r})
    out = RAW / f"kuji_{date.today():%Y%m%d}.csv"
    n = 2
    while out.exists():
        out = RAW / f"kuji_{date.today():%Y%m%d}_{n}.csv"
        n += 1
    cols = ["ip", "sale_ym", "slug", "kuji_title", "price_jpy", "prize", "prize_name", "winners", "kinds"]
    with open(out, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    print("저장:", out.relative_to(ROOT), len(rows), "줄")


if __name__ == "__main__":
    main()
