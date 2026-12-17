# 레퍼런스 링크

> 형식: `- [제목](URL) — 한 줄 메모 (어디에 쓸지)`
> 이미지는 `images/`, 기사/논문 PDF는 `articles/`, 참고할 슬라이드는 `slides-examples/`에 넣기

## 데이터 출처
- [PixRank](https://pixrank.lb-product.com) — pixiv 캐릭터 태그 게시물 수 (H4 캐릭터 인기, 2026-11-27 기준). 인용 시 출처 표기 필수
- [ValueAlmanac](https://valuealmanac.com) — 넨도로이드·figma 야후 옥션 낙찰가 아카이브 (인용 시 판매 수 + 데이터 기준일 함께)
- [Figgy](https://www.figgy.jp) — 피규어 정가·발매일·제조사
- [バンプレストナビ](https://bsp-prize.jp) — 반다이 경품 목록·등장 시기
- [JAIA 메디아 안내](https://jaia.jp/) — 크레인 경품 소매가 상한 1,000엔 (2022-03 개정) → 경품 원가 범위 근거
- [ゲームセンターがなぜ今も生き残っているのか (note)](https://note.com/juicy_ixia480/n/n0842842f441b) — 크레인 원가율 25~30%, 원가 800엔 경품이면 매출 약 3,200엔 → **크레인 기준가 3,000엔(평균 획득 비용 추정)** 근거 (비공식 해설)
- [クレーンゲームの「原価率」「ペイアウト率」 (Game Arcadia)](https://game-geeks.blog.jp/archives/11586288.html) — 원가율 계산식, 이상적 원가율 30% 안팎 (비공식 해설)
- [UFOキャッチャーの原価率 (Yahoo!知恵袋)](https://detail.chiebukuro.yahoo.co.jp/qa/question_detail/q1120279496) — 대형 운영사 25~35% (Q&A 답변, 비공식)
- [クレーンゲームで1つの景品を取るのに使った最高金額 (合同会社CGP)](https://cgp-corp.co.jp/) — 이용자 설문, 최빈 응답 3,000엔 (최고 금액 기준이라 보조 근거)
- 야후 옥션 낙찰 기록 — Firecrawl 야후 옥션 도구로 수집 (최근 약 180일)
- 쿠지 1로트 구성(총 매수·상별 개수) 출처 → `data/manual/kuji_lot.csv`의 `source` 칸: [kimetsu-net.com](https://kimetsu-net.com/) (귀멸 쿠지 로트·아소트 정리), [chara-collection.com](https://chara-collection.com/) (주술 쿠지), [meli-melo.blog.jp](https://meli-melo.blog.jp/) (아소트 수), kujimap.com·Yahoo!知恵袋(검색 결과 요약문). 모두 팬 블로그·비공식 → 발표 시 "비공식 집계" 표기

## 덱에 쓴 제품 사진 (12/18, 사용자 제공)
- 스케일 마키마 1/7 · 넨도로이드 2280 후시구로 토지(©芥見下々／集英社・呪術廻戦製作委員会) · VIBRATION STARS 히메지마 교메이(©吾峠呼世晴／集英社・アニプレックス・ufotable) — 제조사 공식 상품 이미지, 원래 페이지 주소는 미기재 · 쿠지 경품판(최애의 아이)은 매장 사진

## 플랫폼 시세 기능 (12/18 확인, 질문 대비)
- [당근, AI 스마트폰 시세 조회 베타 전국 오픈 (당근 보도자료, 2025-01)](https://about.daangn.com/company/pr/archive/) — 중고폰 시세 · [AI 내 물건 가격 찾기 (바이라인네트워크, 2025-07)](https://byline.network/2025/07/21_danggn/) — 사진으로 예상 가격(파는 사람용)
- [번개장터 내폰시세 (와우테일, 2020-11)](https://wowtale.net/2020/11/16/18242/) — 중고폰 시세
- [メルカリ 相場検索 (메루카리 보도자료, 2025-07)](https://about.mercari.com/press/news/articles/20250714seller_image_search/) — 출품할 때 시세(파는 사람용)
- → 사는 사람이 상품 화면에서 바로 보는 실제 팔린 가격은 굿즈엔 없음 = 우리 제안의 빈자리

## 기사 / 사례 (프리미엄 붙은 굿즈)
- [LINEヤフー、フリマとオークションで「転売対策ポリシー」策定 (ITmedia, 2026-04-23)](https://www.itmedia.co.jp/mobile/articles/2604/23/news082.html) — 야후 옥션·플리마켓이 "메이커 희망소매가를 크게 넘는 출품"과 사재기를 제한. 2025-11 게임, 2026-01 일부 프라모델은 정가 초과 판매 일정 기간 금지 → **정책 제안의 실제 사례** + 우리 데이터의 한계(지정 상품은 고가 출품이 막힘)
- [캐릭터 굿즈, MZ의 '마이크로 재테크' (대구일보, 2026-04-08)](https://www.idaegu.com/news/articleView.html?idxno=660120) — "뽑기 1천 원이 리셀가 3만 원으로", 대학생 인터뷰, 중고나라 키덜트 거래액 +524%(전년 상반기 대비), 가품·사행성 우려 → **발표 오프닝 훅·대학생 공감**
- [Yahoo!ニュース みんなの意見: 転売防止に有効な対策](https://news.yahoo.co.jp/polls/52030) — フリマサイト制限強化 71.8%, 受注生産 16.1%, 個数制限 6.9% (비과학적 온라인 투표) → 제안 근거 보조
- [ガンプラ不足、転売ヤー問題どう解消する？ (日経ビジネス)](https://business.nikkei.com/atcl/seminar/19/00030/021800329/) — 추가 입고 정보 후 발매 다음 달 평균 낙찰가 7,413엔으로 하락 → "공급(재판·수주생산)이 프리미엄을 낮춘다" 사례
- [プレバン人気商品の再販が「抽選」から「受注生産」へ (トイピープル)](https://www.toy-people.com/jp/?p=109379) — 수주생산 = 원하는 사람은 정가에 살 수 있음 → 제안 아이디어
- [バンダイ 強みと戦略](https://www.bandai.co.jp/company/strengths/) — 一番くじ 누적 くじ券 발행 **8.3억 장 이상**(2025-03) → 쿠지 시장 규모
- [キャラクターくじ市場3倍 (日本経済新聞)](https://www.nikkei.com/article/DGXZQOUC210TM0R21C25A2000000/) — 캐릭터 쿠지 시장 확대 (유료 기사, 제목·요약만 인용)
- [バンダイナムコ FACT BOOK 2025 関連市場データ](https://www.bandainamco.co.jp/ir/library/assets/pdf/2025/factbook2025_jp_7-11.pdf) — 일본 피규어 시장 규모(검색 요약 기준 2025년 약 1,200억 엔, 원문 확인 후 인용)
- [日本玩具協会 2025年度玩具市場規模調査](https://www.toys.or.jp/toukei_siryou_data.html) — 일본 완구 시장 규모
- [経済産業省 玩具の価値を考える会 中間取りまとめ (2025-06)](https://www.meti.go.jp/policy/mono_info_service/mono/seikatsuseihin/nichiyo/250630_2.pdf) — 하이그레드 취미 완구 중심으로 2차 유통 시장 발전 언급 → 정책 맥락

## 논문 / 리포트

## 디자인 / 슬라이드 참고
