"""
분석 그림 공통 스타일 (seaborn/matplotlib)
- 한글 폰트: Malgun Gothic (테마에 지정해야 안 깨짐)
- 유형 색: 검증된 기본 팔레트 1~4번 (blue, orange, aqua, yellow), 순서 고정
  대비가 낮은 색이 있어서 유형 이름은 항상 축/라벨에 글자로 함께 씀
- 저장: reports/figures/<이름>.png (200dpi)
"""
from pathlib import Path

import matplotlib.pyplot as plt
import seaborn as sns

ROOT = Path(__file__).resolve().parents[2]
FIG = ROOT / "reports" / "figures"

TYPES = ["scale", "nendoroid", "crane", "kuji"]
TYPE_KO = {"scale": "스케일", "nendoroid": "넨도로이드", "crane": "크레인 경품", "kuji": "쿠지 상위상"}
TYPE_COLOR = {"scale": "#257de0", "nendoroid": "#f47230", "crane": "#00b894", "kuji": "#f2a600"}
IP_ORDER = ["귀멸의 칼날", "주술회전", "체인소 맨"]
INK, MUTED, GRID = "#191919", "#666666", "#e5e7eb"


def setup():
    # 한글은 Malgun Gothic, 맑은 고딕에 없는 일본어 한자(髄·竈 등)는 Yu Gothic으로 대체
    sns.set_theme(style="whitegrid", font="Malgun Gothic", rc={
        "font.family": ["Malgun Gothic", "Yu Gothic"],
        "axes.edgecolor": GRID, "grid.color": GRID, "axes.labelcolor": INK, "text.color": INK,
        "xtick.color": MUTED, "ytick.color": MUTED, "axes.titleweight": "bold",
        "axes.titlesize": 13, "axes.unicode_minus": False, "figure.dpi": 100,
    })


def pct_axis(ax, axis="y"):
    """축 눈금을 +50% / −30% 형식으로"""
    from matplotlib.ticker import FuncFormatter
    fmt = FuncFormatter(lambda v, _: f"{v:+.0%}")   # 마이너스는 ASCII '-' (− 기호는 글꼴에 없음)
    (ax.yaxis if axis == "y" else ax.xaxis).set_major_formatter(fmt)


def zero_line(ax, axis="y", label="기준가 = 0%"):
    (ax.axhline if axis == "y" else ax.axvline)(0, color=INK, lw=1, ls="--", zorder=1)
    if label:
        if axis == "y":
            ax.annotate(label, xy=(1, 0), xycoords=("axes fraction", "data"), xytext=(-4, 4),
                        textcoords="offset points", ha="right", fontsize=9, color=MUTED)


def save(fig, name, note="실제 데이터: 야후 옥션 낙찰가 2026-06~12 (Firecrawl 수집)", n=None):
    # n = 그림에 쓴 개수 (차트 점검 4문: 몇 개로 그린 그림인가) → 출처 줄 끝에 붙임
    if n is not None:
        note = f"{note} · n = {n:,}" if note else f"n = {n:,}"
    if note:
        fig.text(0.01, -0.03, note, fontsize=8, color=MUTED, ha="left", va="top")   # 축 라벨 아래로
    FIG.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIG / f"{name}.png", dpi=200, bbox_inches="tight")
    return FIG / f"{name}.png"
