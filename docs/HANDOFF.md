# 작업 기록 · 이어서 하기

> 다른 PC에서 이어서 작업할 때 이 파일부터 읽으세요. Claude Code에게는 "HANDOFF.md 읽고 이어서 하자"라고 말하면 됩니다.
> 전체 단계와 진행 상태는 `00_goal.md`, 답이 필요한 질문은 `questions.md`.

- 슬라이드(계획 덱): https://yaho-yahu.github.io/figure-premium-analysis/
- 저장소: https://github.com/yaho-yahu/figure-premium-analysis

## 지금 상태 (2026-12-04)
- ✅ **최종 발표 12/18 확정**, 스케일 확인 시트 사용자 조사 완료(42개, 한정 Y 23) → 사용자 작업은 A/B 형태 선택만 남음
- ✅ **수집 단계 완료** (12/4 보강, Firecrawl 약 605크레딧): 쿠지 로트 구성 37/41상, 스케일 상품명 재검색 954건(새 경매 462), 쿠지 15개 추가 469건, 경품 호가 780건, 시장·규제 기사 → 상세는 아래 작업 기록
- ✅ `煉獄杏寿郎 프리잉 1/4 完全版` 정가 297,000엔 → 일반판 36,300엔·한정 N으로 수정 (12/4 사용자 확인)
- ✅ **정제 완료** (12/4): `src/clean/build_dataset.py` + `notebooks/01_clean.ipynb` → `data/processed/figures.csv` 159개(스케일 60·넨도 29·크레인 29·쿠지 41), 낙찰 4,844건 중 3,625건 사용
  - 프리미엄율 중앙값(미리보기): 스케일 −34% · 넨도 −38% · **크레인 +53%** · 쿠지 −82%(기댓값 대비)
  - 넨도로이드는 ValueAlmanac 무료 수집(`src/collect/valuealmanac_scrape.py` → `data/raw/valuealmanac_20261204.csv`, 넨도 31·figma 13)
- ✅ **애니 변수** (사용자 정의: TV 종영일 / 극장판 개봉+1개월, `data/manual/anime_timeline.csv`): "발매 후 새 애니 Y/N"은 거의 전부 Y라 못 씀 → **"애니 시점 후 발매까지 개월"** 사용 (0~6개월 −47% vs 7~12개월 −24%)
- ✅ **EDA 완료** (12/4): `notebooks/02_eda.ipynb`, 그림 `reports/figures/eda_01~08.png`, 공통 스타일 `src/charts/style.py`(Malgun+Yu Gothic, 마이너스는 ASCII)
  - 핵심: 크레인만 기준가 위 · 오래될수록 하락 · 방영 직후 발매 상품 더 하락 · 한정판 −27% vs 일반 −53% · 체인소맨 모든 유형에서 높음 · 넨도는 pixiv 인기 높은 캐릭터가 오히려 낮음(순위상관 −0.46, 주인공 물량 많음?) · 쿠지 상위상 전부 기댓값보다 쌈 · 호가 +27%
- ✅ **검정·회귀·인사이트 완료** (12/4): `03_tests.ipynb`(요약 `reports/tests_summary.csv`), `04_regression.ipynb`(그림 `reg_01_coef.png`), `reports/01_insights.md`
  - 다중회귀(스케일+넨도 76개, R² 0.45): **경과 1년 −20%(p<0.001)**, **방영 직후 발매 −23%(p=0.03)**, 체인소맨·한정판·캐릭터 인기는 함께 넣으면 유의하지 않음
  - 크레인만 회귀: 경과 1년 **+47%**(p=0.004) — 스케일과 반대
  - statsmodels·scipy를 requirements.txt에 추가
- ✅ **A/B 실험 완료** (12/4): 설문 대신 실제 낙찰 자연 실험(`05_experiment.ipynb`, `reports/02_experiment.md`) — **E1 미개봉 +21%**(전 유형 유의), **E2 무료배송**: 낙찰가 +46%지만 총액은 ≈0(착시), E3 1엔 시작 −6%(약함)
- ✅ **총정리 보고서 아티팩트** https://claude.ai/artifact/DJU3utZfQcd29LRa9ZKf4c (원본 `reports/summary.html`)
- ✅ **제안 초안** (12/4): `reports/03_proposal.md` — ① 대학생 "살까 말까 계산기"(`src/charts/calculator_template.html` + `build_calculator.py` → `site/final/calculator/index.html`, 아티팩트 https://claude.ai/artifact/7ZB1fdTi3pKCDEesU426S3) ② 플랫폼 실거래가·총액·상태 표시 ③ 실물 뽑기 확률·기댓값 공개(한국 게임 확률 공개 의무화 2024-03-22의 확장)
  - 계산 규칙: 스케일·넨도 2.4년까지 정가 근처 후 log −0.224/년, 방영 직후 −0.23, 미개봉 ±0.1 / 크레인 +0.29/년 / 쿠지 비복원 추출 확률
- ✅ **최종 덱 시안** (12/4): `site/final/index.html` + `assets/css/final.css` + `assets/js/final.js` + `assets/js/data.js`(← `src/charts/build_deck_data.py`) — 7장 + 부록 2장, `node tools/verify.mjs file:///.../site/final/index.html` 통과(오프닝 영상 404만)
  - 5장 manim 영상 `src/manim/final_scenes.py` KujiDraw → `site/final/assets/media/kuji_draw.mp4`
  - 6장 계산기 iframe(`calculator/index.html#crane`) 발표자 직접 시연, 부록 QR(qrcodejs)
  - 대본 `docs/slides/final_script.md`
  - 표현 정리: 쿠지 59,500엔 = "상자째 사야 확실히 나오는 값(1개당)" (개인이 새 상자를 뽑을 때의 평균은 그 절반쯤) → 계산기·보고서 문구 수정
- ✅ 오프닝 영상용 사진 저장 (12/4): `references/images/opening/` — `01_protagonist_plush.png`(주인공: 앉은 인형), `02_nesoberi_crane_prize.png`(크레인에 넣을 네소베리), `03_both_together.png`(둘이 함께) · git 제외 폴더라 다른 PC로는 따로 옮겨야 함
- 다음: ① 오프닝 영상(위 사진 → Google Flow, Chrome 로그인 필요) → `site/final/assets/media/opening.mp4` ② 사용자 덱 검토 ③ "마무리" 때 커밋·push → Pages 배포 (`/final/`)

## 이전 상태 (2026-11-28)
- ✅ 수집 거의 완료: 스케일 낙찰(11/27) + 경품·쿠지 낙찰 2,535건 + 호가 1,063건(11/28). 남은 것: 넨도(ValueAlmanac), 사용자 시트(Q15)

### 이전 (2026-11-20)
- ✅ 1단계(주제·계획 발표 덱 11장) 완료 → `site/index.html`
- ✅ 기말 프로젝트 시작: 목표를 "분석 → 인사이트 → A/B 실험 → 제안"으로 확장
- ✅ 폴더 구조 재정리 (11/20)
- ✅ 수집 대상 확정 (11/20): 귀주톱 3작품 × 3유형, 일본 주력, 쿠지·크레인 경품 기준가 정의 → `decisions.md`
- ✅ 최종 발표 12월 2주차, HTML 덱, 1인 프로젝트

## 다음에 할 일
1. 일본 출처(스루가야·메루카리·야후옥션)·MyFigureCollection 이용약관·robots.txt 확인 → 출처별로 가져올 수 있는 것 정리
2. 귀주톱 피규어 목록 만들기 (정가·출시일·한정 여부) → 중고 판매가 붙이기 (`src/collect/`)
3. `docs/02_plan.md`에 범위 변경(귀주톱, 아크릴 제외)·기준가 정의·A/B 실험·제안 단계 반영

## 작업 기록
### 2026-12-04 · 보강 수집 (사용자 승인 700크레딧 → 실제 약 605)
- 쿠지 로트 구성(Q10 해결): 팬 블로그(robots 허용, 무료 직접 접속) + 검색 요약 → `data/manual/kuji_lot.csv` 41상 중 37상 기준가 계산. 예) 渋谷事変 弐 C賞 = 700엔×66장÷1 = **46,200엔**, 레제편 A賞 = 850×70÷1 = 59,500엔 → 쿠지 상위상은 낙찰가가 1회 가격보다 훨씬 높아도 "기댓값 기준"으로는 손해일 수 있음 (발표 포인트 후보)
- 스케일 상품명 재검색 54개 검색어(`src/collect/make_scale_queries.py` → `scale_queries_20261204.csv`) → 954건, 그중 462건이 처음 보는 경매 → 정제 때 스케일 피규어 60개 이상 가능성
- 쿠지 후보 15개 추가(라스트원상 등, 기준가 계산 가능한 것만) → 경품 총 71개(크레인 30·쿠지 41)
- 경품 호가(OPEN) 40개 추가 → 경품 57개 검색어 호가 확보
- 기사: LINEヤフー 転売対策ポリシー(2026-04, 정가 초과 출품 제한), 대구일보 MZ 굿즈 리셀, 반다이 一番くじ 8.3억 장 등 → `references/links.md`
- 메루카리 검증 시도 → 상품 목록이 내부 API(robots 금지)로만 나와 **불가, 제외**
- 저장기 `save_yahoo_items.py`에 `--prefix=` / `--not-prefix=` 추가(한 묶음에 스케일·쿠지가 섞였을 때 나눠 저장), 결과가 작으면 `cat o.jsonl o.jsonl`로 2번 출력해 파일로 저장되게 하고 저장기가 중복 제거
- 다음: 정제 `01_clean` (넨도는 ValueAlmanac 무료로 받기)

### 2026-11-28 · 경품·쿠지 낙찰 + 호가 수집 (Firecrawl 약 560크레딧)
- 사용자 요청: 12/2 크레딧 충전 전에 **사용자 작업 없이** 할 수 있는 수집으로 약 600크레딧 사용
- ✅ **경품 후보 56개 전부 수집** (크레인 30 · 쿠지 26, `data/manual/prize_candidates.csv` 그대로) → 고유 낙찰 **2,535건** (크레인 1,445 · 쿠지 1,090)
  - 검색어 표: `src/collect/prize_queries.csv`. 묶음 판매 제외 키워드 `-まとめ -セット -点 -他`가 잘 먹힘 (예: 228→138건)
  - 거래 많은 23개 검색어는 2페이지(51~100번째)까지 받음
  - 결과가 적은 것: VIBRATION STARS 伊之助 3건, VSP 禰豆子 8건 → 정제 때 5건 미만이면 제외 후보
- ✅ **판매 중 호가(OPEN) 1,063건**: 경품 17개 + 스케일(鬼滅 1/8 4페이지, 呪術 1/7·1/8, 鬼滅 1/7, チェンソーマン 1/7·1/4) → 계획 덱 8장 "호가 vs 실거래가" 비교용
- ✅ 스케일 보강: `<작품> スケールフィギュア` 검색 → 11/27분과 안 겹치는 낙찰 55건 (스케일 60개 목표 채우는 데 사용)
- 새 저장기 `src/collect/save_yahoo_items.py`: 여러 검색 결과를 한 번에 저장, 검색어별 total을 `_meta.csv`로. **주의: 결과 순서가 호출 순서와 다르게 섞여 옴** → 위치로 자르지 말고 `query`/`status`로 고를 것
- 저장 방법(이번에 확정): 검색 10개를 한 번에 호출(50크레딧) → 결과는 Firecrawl 작업공간에 보관(5분) → `firecrawl bash`로 jq 13칸 줄 출력(**0크레딧**) → 크면 tool-results 파일로 저장됨 → 저장기 실행
- 크레딧: 약 715 → 약 **155** 남음 (12/2 1,000 충전)
- 다음: ① 정제 노트북 `01_clean` 시작 (경품·쿠지 버전 나누기, 스케일 60개 다시 묶기) ② 쿠지 상별 당첨 수(Q10) 웹 검색 ③ 넨도(ValueAlmanac) 표

### 2026-11-27 · 출처 확정 · 스케일 수집 완료
- 출처 조사·확정 → `docs/data_sources.md`, `decisions.md` (라쿠텐은 관리화면 점검으로 보류, figurememo는 약관상 사람이 직접 보는 용도만)
- 발표 방향 저장 → `docs/slides/final_deck.md` (3분 30초·동료평가·대학생 청중·Flow 영상)
- **스케일 낙찰 수집 완료**: 야후 옥션 12개 검색어(3작품 × 1/4·1/6·1/7·1/8) → 고유 경매 **1,028건**, 잡음(묶음·개러지킷·정크·경품 섞임) 걸러내면 약 **910건** (귀멸 413 · 주술 272 · 체인소맨 225)
  - 파일: `data/raw/yahoo_probe|scale_p1|scale_p2|scale_p3_20261127.csv`
  - 저장 방법: Firecrawl 결과를 bash `jq`로 13칸 줄로 뽑으면 Claude Code가 tool-results 파일로 저장 → `python src/collect/save_yahoo_dump.py <파일> <태그>`로 `data/raw/`에 CSV. **결과가 작으면 화면에 바로 와서 파일로 안 남으니 13칸 형식으로 크게 뽑을 것**
- Firecrawl 사용: 오늘 약 170크레딧 → 잔액 약 715 (12/2에 1,000 충전)
- ✅ 스케일 피규어별 묶기: `src/collect/group_scale.py` → 피규어 160개 중 **낙찰 5건 이상 + 제조사 확인 = 42개(낙찰 644건)** (귀멸 19 · 주술 13 · 체인소맨 10). 목표 60보다 적음
- ✅ Figgy 수집 509개(`data/raw/figgy_items_20261127.jsonl`) → 스케일 42개 매칭(`src/collect/match_figgy.py` → `data/processed/scale_figures_matched.csv`): 자동일치 26 · 확인필요 16 → 사용자 확인 시트 `data/manual/scale_check.csv` (Q15)
- ✅ 반다이 경품 목록 `data/raw/bsp_prize_20261127.csv`, 크레인 기준가 1,000엔으로 변경
- ✅ 캐릭터 인기: `data/manual/character_popularity.csv` 40/41명 (사용자 pixiv 직접 검색, 텐겐·도우마는 추정)
- 다음: ① 쿠지·크레인 후보 목록 → 사용자 확인 ② 경품 수집 ③ 공식 인기투표 조사 ④ 넨도(ValueAlmanac) 표 만들기


### 2026-11-20 · 기말 프로젝트 시작
- 폴더 재정리: `DESIGN.md`·`yaho.md` → `docs/guides/`, 슬라이드 계획 → `docs/slides/plan_deck.md`, `작업기록.txt`는 이 파일과 내용이 겹쳐 삭제
- 새 폴더: `src/collect/`, `notebooks/`, `reports/figures/`, `data/experiment/`
- 새 소통 파일: `docs/00_goal.md`(로드맵), `docs/questions.md`(열린 질문), `data/README.md`(데이터 사전)

### 2026-10-16 ~ 10-21 · 1단계 계획 덱
1. **주제 정하기**: 피규어(스케일/넨도로이드/경품) × 인기 IP 4~6개. 경품은 정가가 없어 기준가 필요
2. **디자인**: `docs/guides/DESIGN.md`(Jobright 스타일: 민트 #00f0a0 · 검정 · 흰색, Titillium Web + Inter, 한글 Noto Sans KR)
3. **1차 시안**: Claude Artifact 슬라이드 → anime.js 실행 불가로 폐기 (`archive/artifact-sample/`)
4. **2차(현재)**: 직접 만든 HTML 덱 `site/`
   - anime.js: 숫자 카운트업, 차트 그리기, 순차 등장 (`site/assets/js/deck.js`)
   - manim 영상 3편: 프리미엄율 공식, 회귀선 맞추기, 상관≠인과 (`src/manim/scenes.py`)
   - seaborn 차트 2개: 유형별 분포, 호가 vs 실거래가 (`src/charts/`)
   - 모든 차트는 **가상 데이터**이며 슬라이드에 표기
5. **검증 루프**: `tools/verify.mjs` 3회 반복으로 문제 7개 수정, 100% 배율 잘림 수정
6. **Google Flow 이미지 4장** → `site/assets/img/flow/*.jpg` (원본 PNG는 `references/images/flow/`, git 제외)
7. **배포**: `main` push → Actions가 `site/`를 Pages에 자동 배포

## 새 PC 준비 체크리스트
- [ ] `git clone https://github.com/yaho-yahu/figure-premium-analysis.git`
- [ ] Python 3.14+: `pip install -r requirements.txt`
- [ ] Node 24+: `cd tools && npm install` (검증용 playwright-core, **Chrome 설치 필요**)
- [ ] `gh auth login` 후 `gh auth refresh -s workflow`, `gh auth setup-git`
- [ ] git 작성자: `git config user.name yaho-yahu` + GitHub noreply 이메일
- [ ] Google Flow 작업 시: Claude in Chrome 확장 설치·로그인 후 `claude --chrome`
- [ ] git에 없는 파일은 따로 옮기기: `references/images|articles|slides-examples/`, `data/raw/`

## 알아둘 점
- seaborn은 `set_theme(font="Malgun Gothic")`처럼 테마에 폰트를 지정해야 한글이 안 깨짐. manim도 Malgun Gothic (Windows 기준)
- manim 출력물은 `.manim_media/`(git 제외)에 생기므로 `site/assets/media/`로 복사 (README 참고)
- `deck.js`는 `?shot=1`을 붙이면 애니메이션 끝 상태로 바로 이동 (검증 스크린샷용)
- `deck.js`의 슬라이드별 builder가 반복 애니메이션을 배열로 return하면 슬라이드를 넘길 때 자동으로 멈춤
- anime.js v3는 `anime.stagger(..., { from: 'random' })` 미지원 (타임라인이 NaN). 무작위 순서는 `delay: el => ...`
- 검증은 1920×1080만 보므로 노트북 크기(1536×730)도 따로 확인
