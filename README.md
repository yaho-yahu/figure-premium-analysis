# 서브컬쳐 피규어 중고 프리미엄 분석

데이터분석 기말 프로젝트: 중고 피규어/굿즈의 **프리미엄율**을 실제 데이터로 분석하고, A/B 테스트로 확인한 뒤 행사·서비스·정책을 제안합니다.

- 📽 계획 발표 슬라이드: https://yaho-yahu.github.io/figure-premium-analysis/ (`site/`가 자동 배포됨)
- 🗺 진행 상태: [`docs/00_goal.md`](docs/00_goal.md)

> 🔁 **이어서 작업하려면 [`docs/HANDOFF.md`](docs/HANDOFF.md)부터 읽으세요.**

## 폴더 구조

| 경로 | 내용 |
|---|---|
| `docs/` | 목표·계획·결정 로그·열린 질문 · `guides/`(디자인·제작 기준) · `slides/`(덱 계획) |
| `src/collect/` | 데이터 수집 코드 |
| `data/` | `raw/`(원본, git 제외) · `processed/`(분석용) · `experiment/`(A/B) · `README.md`(데이터 사전) |
| `notebooks/` | 분석 노트북 (정제 → EDA → 검정 → 회귀 → 실험) |
| `reports/` | 인사이트 · 실험 결과 · 제안서 · `figures/` |
| `site/` | **배포되는 슬라이드** (`index.html` 계획 덱, `final-deck/` 최종 발표 덱) |
| `src/manim/` · `src/charts/` | 슬라이드용 manim 영상 · seaborn 차트 소스 |
| `tools/` | 슬라이드 검증 스크립트 (Playwright) |
| `references/` · `inbox/` · `archive/` | 레퍼런스 · 임시 투척함 · 이전 시안 |
## 다른 PC에서 이어서 작업하기

```bash
git clone https://github.com/yaho-yahu/figure-premium-analysis.git
cd figure-premium-analysis

pip install -r requirements.txt        # seaborn, manim
cd tools && npm install && cd ..       # 검증용 (Chrome 설치 필요)
```

### 차트·영상 다시 만들기
```bash
python src/charts/eda_preview.py
python src/charts/ask_vs_sold.py

cd src/manim
python -m manim -qh --format=mp4 -o premium_formula --media_dir ../../.manim_media scenes.py PremiumFormula
python -m manim -qh --format=mp4 -o regression_fit  --media_dir ../../.manim_media scenes.py RegressionFit
python -m manim -qh --format=mp4 -o confounder      --media_dir ../../.manim_media scenes.py Confounder
cp ../../.manim_media/videos/scenes/1080p60/*.mp4 ../../site/assets/media/
```

### 검증
```bash
node tools/verify.mjs     # 슬라이드별 스크린샷 + 화면 넘침/글자 크기/콘솔 에러 점검 → .verify/
node tools/motion.mjs     # 애니메이션 중간 프레임 캡처
```

### 배포
`main` 브랜치에 push하면 GitHub Actions가 `site/`를 Pages에 자동 배포합니다.

## 슬라이드 조작
`←` `→` / 클릭으로 이동 · `F` 전체화면 · URL 끝에 `#3`을 붙이면 3번 슬라이드로 이동
