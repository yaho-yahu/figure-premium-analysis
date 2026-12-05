"""
ValueAlmanac(넨도로이드·figma 야후 옥션 낙찰가 아카이브) 귀주톱 수집
--------------------------------------------------------------------
- robots.txt 전부 허용, 계정 불필요. 요청 사이 2초 간격.
- 시리즈 페이지 3개에서 상품(SKU) 목록 → 각 상품 페이지의 JSON-LD(구조화 데이터)에서
  일본어 이름·발매월·정가·낙찰 중앙값·판매 수·첫/마지막 낙찰일을 읽고,
  본문에서 미개봉(Sealed)/개봉(Opened) 중앙값과 건수를 읽는다.
- 인용 규칙(사이트 안내): 출처 ValueAlmanac + 페이지 링크 + 판매 수 + 데이터 기준일

결과: data/raw/valuealmanac_<날짜>.csv (덮어쓰지 않음)
사용법: python src/collect/valuealmanac_scrape.py
"""
import csv
import html
import json
import re
import time
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
UA = {"User-Agent": "Mozilla/5.0 (student research; figure premium analysis)"}
SERIES = {"주술회전": "jujutsu-kaisen", "귀멸의 칼날": "demon-slayer-kimetsu-no-yaiba", "체인소 맨": "chainsaw-man"}


def get(url):
    time.sleep(2)
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30).read().decode("utf-8", "ignore")


def num(s):
    return int(s.replace(",", "")) if s else ""


def parse_sku(ip, slug, t):
    ld = {}
    for block in re.findall(r'application/ld\+json">(.*?)</script>', t, re.S):
        d = json.loads(block)
        if d.get("@type") == "Product":
            ld = d
    prop = {p["name"]: p["value"] for p in ld.get("additionalProperty", [])}
    text = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<script.*?</script>", "", t, flags=re.S))))
    sealed = re.search(r"Sealed ¥([\d,]+) \((\d+)\)", text)
    opened = re.search(r"Opened ¥([\d,]+) \((\d+)\)", text)
    trend = re.search(r"sales · (rising|falling|flat|steady)[^·]*?([+-]?\d+%)?", text)
    return {
        "ip": ip, "sku": slug, "line": ld.get("category", ""), "name_en": ld.get("name", ""),
        "name_jp": ld.get("alternateName", ""), "maker": (ld.get("manufacturer") or {}).get("name", ""),
        "release_ym": ld.get("releaseDate", ""), "retail_jpy": prop.get("Retail price (MSRP)", ""),
        "median_jpy": prop.get("Median sold price", ""), "n_sales": prop.get("Recorded sales", ""),
        "first_sale": prop.get("First recorded sale", ""), "last_sale": prop.get("Latest recorded sale", ""),
        "median_sealed_jpy": num(sealed.group(1)) if sealed else "", "n_sealed": int(sealed.group(2)) if sealed else "",
        "median_opened_jpy": num(opened.group(1)) if opened else "", "n_opened": int(opened.group(2)) if opened else "",
        "trend": " ".join(x for x in (trend.groups() if trend else []) if x),
        "url": f"https://valuealmanac.com/sku/{slug}",
    }


def main():
    rows = []
    for ip, s in SERIES.items():
        t = get(f"https://valuealmanac.com/series/{s}")
        skus = sorted(set(re.findall(r"/sku/((?:nendoroid|figma)-[a-z0-9-]+)", t)))
        print(ip, len(skus), "개")
        for slug in skus:
            rows.append(parse_sku(ip, slug, get(f"https://valuealmanac.com/sku/{slug}")))
    out = RAW / f"valuealmanac_{date.today():%Y%m%d}.csv"
    n = 2
    while out.exists():
        out = RAW / f"valuealmanac_{date.today():%Y%m%d}_{n}.csv"; n += 1
    with open(out, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)
    print(len(rows), "개 저장 →", out.relative_to(ROOT))


if __name__ == "__main__":
    main()
