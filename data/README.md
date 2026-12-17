# 데이터 사전

> 컬럼이 생기거나 바뀌면 여기를 먼저 고칩니다. (지금은 계획 덱 6장 기준 초안)

## 폴더
| 경로 | 내용 | git |
|---|---|---|
| `raw/` | 사이트에서 받은 원본 그대로. 파일명 `<출처>_<YYYYMMDD>.csv`. 수정 금지 | 제외 |
| `processed/` | 정제·병합한 분석용 데이터 (`figures.csv`: 피규어 1개 = 1줄) | 포함 |
| `experiment/` | A/B 테스트 자료·응답 | 포함 |

## `raw/yahoo_*_20261128.csv` — 경품·쿠지 낙찰 + 판매 중 호가 (2026-11-28, `src/collect/save_yahoo_items.py`)
| 파일 | 내용 | 건수 |
|---|---|---|
| `yahoo_prize_p1~p3`, `yahoo_prize_page2a/b` | 크레인 경품 30개 + 쿠지 일부 2페이지 낙찰(CLOSED) | 아래 합계 |
| `yahoo_kuji_p1~p3` | 쿠지 26개 낙찰(CLOSED) + 결과 적던 크레인 4개 재검색 | |
| → 경품·쿠지 낙찰 합계 | 2,845줄 / **고유 경매 2,535건** (크레인 1,445 · 쿠지 1,090), 2026-06-01~11-28 | |
| `yahoo_open_p1~p3` | **판매 중(OPEN) 호가**: 경품 17개 + 스케일 7개 검색 | 1,146줄 / 고유 1,063 |
| `yahoo_scale_extra` | `<작품> スケールフィギュア` 낙찰 (11/27 수집분과 안 겹치는 것 55건) | 140 |
- 칼럼: 11/27 스케일 파일과 같은 13칸 (`query, auction_id, end_date, price_jpy, condition, bid_count, watch_count, is_fleamarket, title, url, seller_id, start_time, shipping_fee`)
  - OPEN 파일만 2칸 더: `buy_now_price`(즉시구매가), `end_time`(종료 예정 시각). OPEN의 `price_jpy`는 **현재가(호가)**, `end_date`는 종료 **예정**일
- `_meta.csv`: 검색어별 `total`(전체 건수)·`next_offset`·평균/최저/최고가
- 검색어 ↔ 경품 후보 연결표: `src/collect/prize_queries.csv` (`source_id`는 `manual/prize_candidates.csv`와 같음). 실제 검색어에는 묶음 판매 제외 키워드 ` -まとめ -セット -点 -他`가 붙어 있음
- ⚠️ 정제 때 주의: 같은 라인업의 **다른 버전**(예: MAXIMATIC 五条悟 Ⅰ/Ⅱ, レゼ カフェ二道ver./夜の学校ver.)이 섞여 있음 → 제목으로 나눠야 함. 한 검색어에 다른 상(賞)이 같이 걸린 제목(예: "A賞 … B賞 …")은 제외

## `raw/yahoo_*_20261204.csv` — 2차 보강 수집 (2026-12-04, Firecrawl 약 605크레딧)
| 파일 | 내용 | 건수 |
|---|---|---|
| `yahoo_scale_name_p1~p6` | 스케일 **상품명 재검색** 54개 검색어 (`src/collect/scale_queries_20261204.csv`, 분석용 42개 + 낙찰 3~4건 후보 25개를 커버) | 957줄 / 고유 954, 그중 11/27~28에 없던 경매 462 |
| `yahoo_kuji_add_p1~p2` | 쿠지 15개 추가 (로트 구성을 아는 회차의 라스트원상·추가 상) | 473줄 / 고유 469 |
| `yahoo_open_p4~p7` | 판매 중 호가 추가 40개 경품 → 11/28분과 합쳐 경품 57개 검색어의 호가 확보 | 798줄 / 고유 780 |
- 칼럼은 11/28 파일과 같음 (CLOSED 13칸, OPEN 15칸). `_meta.csv`도 같음
- 스케일 검색어는 버전을 넣지 않아서(예: 煉獄 アニプレックス 1/8 → 無限列車·玖ノ型이 함께 걸림) 정제 때 제목으로 나눠야 함. `figure_keys` 칸이 어느 피규어용 검색어인지 알려줌
- ⚠️ `一番くじ 呪術廻戦 渋谷事変 C賞 宿儺`(11/28)에는 **弐(2024-01)와 参(2024-10)의 C賞 宿儺가 섞여** 있음 → 제목의 弐/参으로 나누기

## `manual/anime_timeline.csv` — 애니 방영·개봉 연표 (2026-12-04, ja.wikipedia)
- 1줄 = TV 시즌 또는 극장판. `anime_point` = TV는 **공식 종영일**, 극장판은 **개봉일 + 1개월** (사용자 결정 12/4)
- `use`=N: 새 내용이 아닌 것(특별편집판·월드투어 선행상영·리바이벌 상영) → 계산에서 제외

## `manual/kuji_lot.csv` — 쿠지 1로트 구성과 기준가 (2026-12-04, Claude가 웹에서 조사)
- 쿠지 상 1개 = 1줄: `price_jpy`(1회 가격) · `lot_size`(1로트 총 매수) · `prize_count`(1로트 안의 그 상 개수) · `base_jpy`(기준가) · `source`(출처) · `note`
- **기준가 = 1회 가격 × 로트 매수 ÷ 그 상 개수** (그 상 하나가 나올 때까지 드는 평균 비용). 라스트원상은 로트를 전부 사야 받으므로 `1회 가격 × 로트 매수`
- 41줄 중 37줄 계산 완료. 빈칸 4줄: 渋谷事変 肆(로트 매수 미확인, 3줄) · 레제편 2탄 B상(개수 미확인)
- 출처는 팬 블로그·검색 요약(비공식) → 발표에 "비공식 집계" 표기

## `processed/scale_listings.csv` · `scale_figures.csv` (2026-11-27, `src/collect/group_scale.py`로 생성)
- `scale_listings.csv`: 야후 옥션 스케일 낙찰 1건 = 1줄. 제목에서 읽은 `character`·`maker`·`scale`·`version`, 뺀 이유 `exclude_reason`(묶음판매·개러지킷·정크·경품 섞임 등), 피규어 열쇠 `figure_key`(작품|캐릭터|제조사|스케일|버전)
- `scale_figures.csv`: 피규어 열쇠 1개 = 1줄. `n_sales`(낙찰 수), `median_jpy`(낙찰가 중앙값), `median_new_jpy`(미개봉만), 최저·최고가, 첫/마지막 낙찰일, 예시 제목
- 분석에는 **낙찰 5건 이상 + 제조사 확인된 피규어만** 사용 (`maker != 제조사미상`)

## `processed/figures.csv` — 분석용 피규어 표 (2026-12-04, `src/clean/build_dataset.py` · `notebooks/01_clean.ipynb`)
피규어 1개 = 1줄, 낙찰 5건 이상만. 스케일 60 · 넨도로이드 29 · 크레인 29 · 쿠지 41 = **159개** (프리미엄율 계산 가능 147개)

| 컬럼 | 뜻 |
|---|---|
| `figure_id` | 피규어 열쇠. 스케일=`작품|캐릭터|제조사|스케일|버전`, 넨도=`nendoroid-번호`, 크레인=반다이 상품ID, 쿠지=`회차슬러그|상` |
| `type` | scale / nendoroid / crane / kuji |
| `ip`, `character` | 작품(한국어), 캐릭터(일본어 표기 — `manual/character_popularity.csv`와 연결) |
| `maker`, `scale`, `version`, `name` | 제조사, 스케일(1/7 등), 버전(극장판·バニー 등), 상품명 |
| `n_sales`, `median_jpy` | 정제 후 낙찰 수, 낙찰가 중앙값(엔) |
| `median_new_jpy`, `n_new` | 미개봉(NEW)만의 중앙값·건수 |
| `first_sale`, `last_sale` | 첫/마지막 낙찰일 (2026-06 ~ 12) |
| `base_jpy`, `base_kind` | 기준가와 종류: 정가 / 크레인 평균 획득 비용 추정 3,000엔(12/11, 이전 1,000엔) / 쿠지 기댓값 |
| `premium_rate` | **낙찰가 중앙값 ÷ 기준가 − 1** (종속변수 Y) |
| `release_ym`, `months_since_release` | 발매월, 2026-11 기준 경과 개월 (H5) |
| `is_limited` | 한정 여부 Y/N (스케일만, H1) |
| `info_source` | 기준가 출처: 사용자 확인(figurememo) / Figgy 자동매칭(미확인) / ValueAlmanac / 반다이 / 쿠지 로트 출처 |
| `kuji_tier`, `draw_price_jpy`, `lot_size`, `prize_count` | 쿠지 상, 1회 가격, 1로트 매수, 그 상 개수 |
| `ratio_to_draw` | 쿠지 낙찰가 ÷ 1회 가격 (1회 가격의 몇 배에 팔리나) |
| `char_pixiv` | 캐릭터 pixiv 전연령 작품 수 (H4) |
| `n_anime_after_release`, `anime_after_release` | 발매 **후** 나온 새 애니 시점 수 / 있나(Y/N). 애니 시점 = TV 종영일, 극장판 개봉+1개월 (`manual/anime_timeline.csv`) |
| `months_after_last_anime` | 발매 **직전** 애니 시점에서 몇 개월 뒤에 발매됐나 (작을수록 방영 직후 붐에 맞춰 나온 상품) |
| `ask_n`, `ask_median_jpy` | 판매 중 호가 건수·중앙값 (호가 vs 낙찰가) |

- `listings_sold.csv` / `listings_ask.csv`: 낙찰·호가 1건 = 1줄. `exclude_reason`이 비어 있는 것만 분석에 씀. `figure_id`로 figures.csv와 연결
