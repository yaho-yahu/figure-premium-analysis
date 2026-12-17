# 서브컬쳐 굿즈 프리미엄 분석 프로젝트

## 과제 (기말 프로젝트)
중고 피규어/굿즈 프리미엄율을 **실제 데이터로 분석 → 인사이트 → A/B 테스트 등 실험 → 행사·서비스·정책 제안**, 최종 발표 덱으로 발표.
(1단계였던 "주제 + 분석 계획 HTML 덱"은 10/21 완료)

## 작업 시작 전 읽을 것 (이 순서로)
1. `docs/00_goal.md` — 최종 목표 · 단계별 진행 상태
2. `docs/HANDOFF.md` — 최근 작업 기록 · 다음 할 일
3. `docs/questions.md` — 사용자 답을 기다리는 질문
4. `docs/decisions.md` — 확정 사항 (이걸 어기지 않기)

## 폴더 구조
| 경로 | 용도 |
|---|---|
| `docs/` | 목표·계획·결정·소통 (아래 "소통 파일" 참고) |
| `docs/01_topic.md`, `02_plan.md` | 주제 · 데이터분석 계획 (분석 방법이 바뀌면 여기 갱신) |
| `docs/guides/` | `DESIGN.md`(슬라이드 디자인, UI 작성 전 필독) · `yaho.md`(슬라이드 제작 요구사항) |
| `docs/slides/` | 덱별 슬라이드 계획: `plan_deck.md`(계획 발표), `final_deck.md`(최종 발표, 예정) |
| `src/collect/` | 데이터 수집(크롤링) 코드 |
| `data/raw/` | 수집 원본. **수정·덮어쓰기 금지**, git 제외. 파일명 `<출처>_<YYYYMMDD>.csv` |
| `data/processed/` | 정제된 분석용 데이터 |
| `data/experiment/` | A/B 테스트 설계물·응답 데이터 |
| `data/README.md` | 데이터 사전 (컬럼 정의) — 컬럼이 생기거나 바뀌면 갱신 |
| `notebooks/` | 분석 노트북, 번호순 실행: `01_clean` → `02_eda` → `03_tests` → `04_regression` → `05_experiment` |
| `reports/` | 결과 글: `01_insights.md`, `02_experiment.md`, `03_proposal.md` · 그림은 `reports/figures/` |
| `site/` | 슬라이드 (GitHub Pages). `index.html` = 계획 덱(제출 URL, 건드리지 않기), `final-deck/` = 최종 덱 (열기: 맨 위 `최종발표덱_열기.bat` 더블클릭) |
| `src/manim/`, `src/charts/` | 슬라이드용 manim 영상 · seaborn 차트 소스 → `site/assets/` |
| `tools/` | 슬라이드 검증: `node tools/verify.mjs`, `node tools/motion.mjs` |
| `references/` | 레퍼런스 (링크는 `links.md`) |
| `inbox/` | 사용자가 분류 없이 던지는 파일 |
| `archive/` | 이전 시안 |

## 소통 파일 (Claude ↔ 사용자)
- **`docs/00_goal.md`**: 단계 표. 단계가 끝나면 상태 갱신
- **`docs/questions.md`**: Claude가 결정 못 하는 것은 여기 질문으로 올리고 채팅에서도 알림. 답이 나오면 `decisions.md`로 옮기고 삭제
- **`docs/decisions.md`**: 확정 사항만, 날짜와 함께
- **`docs/HANDOFF.md`**: 큰 작업을 마칠 때마다 "한 일 / 다음 할 일" 갱신
- **`docs/todo_user.md`**: 사용자가 직접 해야 하는 일 목록 (급한 순서). 새 사용자 작업이 생기거나 끝나면 갱신
- **`inbox/`**: 사용자가 "inbox 확인"이라고 하면 읽고 분류·요약한 뒤 알맞은 폴더로 옮김

## 저장소 / 배포
- GitHub: `yaho-yahu/figure-premium-analysis` (public), `main` push → Actions가 `site/`를 Pages 배포
- 가상 데이터로 만든 차트는 슬라이드에 반드시 "가상 데이터" 표기

## 슬라이드 제작 요구사항 (`docs/guides/yaho.md`)
- 모션그래픽 차트를 많이: anime.js(메인), manim(개념 영상), seaborn(차트 이미지)
- 이미지 에셋은 Claude in Chrome으로 Google Flow에서 생성 (오리지널 디자인만)
- 계획 먼저 → 제작 → 검증 루프
- 배포는 gh CLI로 GitHub Pages
- GitHub/Google Flow 로그인이 필요하면 즉시 사용자에게 요청

## Claude 작업 규칙
- 사용자와 대화는 한국어. 사용자는 데이터분석 입문자 → 용어는 쉽게 풀어서, 코드에는 한글 주석
- 데이터 수집은 각 사이트 이용약관·robots.txt 범위 안에서
- 레퍼런스를 인용할 때는 `references/links.md`의 출처를 함께 표기
