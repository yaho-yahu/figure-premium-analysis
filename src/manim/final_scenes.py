"""최종 덱용 manim 영상 (실제 데이터 기반).

KujiDraw: 쿠지 A상(예: 레제편) — 70장 중 1장. 중고 시세(16,499엔)만큼 뽑으면 19번,
          그 안에 A상이 나올 확률 27%(새 상자 기준, 비복원 추출 = 19/70).
          상자를 통째로 사야(70장 × 850엔 = 59,500엔) 확실히 나온다.
          12/18 사용자: 화면 글자는 "쿠지 A상"으로, 덱에서 원래 속도(1배)로 틀어도 약 5초에 끝나게 짧게.
          글자가 나오는 장면(꽝 73%, 상자째)은 읽을 수 있게 잠깐 멈춤.

렌더:
  python -m manim -qh --format=mp4 -o kuji_draw src/manim/final_scenes.py KujiDraw
  → media/videos/final_scenes/1080p60/kuji_draw.mp4 를 site/final-deck/assets/media/ 로 복사
"""
from manim import (
    DOWN, LEFT, RIGHT, UP, UL, FadeIn, FadeOut, Indicate, LaggedStart, Rectangle, RoundedRectangle,
    Scene, Text, VGroup, ValueTracker, Write, always_redraw, config, linear, rate_functions,
)

FONT = "Malgun Gothic"
INK, MINT, MUTED, PAPER, MISS = "#111111", "#00f0a0", "#5b6470", "#ffffff", "#e3e6ea"
N, PRICE, USED, DRAWS = 70, 850, 16499, 19


def kt(s, size=36, color=INK, weight="BOLD"):
    return Text(s, font=FONT, font_size=size, color=color, weight=weight)


class KujiDraw(Scene):
    def construct(self):
        self.camera.background_color = PAPER

        # 상자: 10열 × 7행 = 70장
        tickets = VGroup(*[RoundedRectangle(width=0.62, height=0.82, corner_radius=0.08, fill_color=INK,
                                            fill_opacity=1, stroke_width=0) for _ in range(N)])
        tickets.arrange_in_grid(rows=7, cols=10, buff=0.12).scale(0.72).to_edge(LEFT, buff=0.6).shift(DOWN * 0.45)
        title = kt("쿠지 A상: 70장 중 1장", 40).to_corner(UL, buff=0.6)
        self.play(FadeIn(title, shift=DOWN * 0.2), LaggedStart(*[FadeIn(t, scale=0.6) for t in tickets], lag_ratio=0.012), run_time=0.6)

        # 오른쪽: 뽑은 횟수 · 쓴 돈 · 나올 확률 막대
        n = ValueTracker(0)
        right_x = 0.0
        lab_n = kt("뽑은 횟수", 28, MUTED, "NORMAL").move_to([right_x, 2.3, 0], aligned_edge=LEFT)
        val_n = always_redraw(lambda: kt(f"{int(n.get_value())}번", 60).next_to(lab_n, DOWN, buff=0.12, aligned_edge=LEFT))
        lab_m = kt("쓴 돈", 28, MUTED, "NORMAL").move_to([right_x + 2.9, 2.3, 0], aligned_edge=LEFT)
        val_m = always_redraw(lambda: kt(f"{int(n.get_value()) * PRICE:,}엔", 60).next_to(lab_m, DOWN, buff=0.12, aligned_edge=LEFT))
        lab_p = kt("A상이 나올 확률", 28, MUTED, "NORMAL").move_to([right_x, 0.1, 0], aligned_edge=LEFT)
        track = Rectangle(width=6.2, height=0.5, fill_color=MISS, fill_opacity=1, stroke_width=0).next_to(lab_p, DOWN, buff=0.25, aligned_edge=LEFT)

        def fill():
            w = max(0.001, 6.2 * n.get_value() / N)
            return Rectangle(width=w, height=0.5, fill_color=MINT, fill_opacity=1, stroke_width=0).move_to(track.get_left(), aligned_edge=LEFT)
        bar = always_redraw(fill)
        val_p = always_redraw(lambda: kt(f"{round(n.get_value() / N * 100)}%", 60).next_to(track, DOWN, buff=0.2, aligned_edge=LEFT))
        self.play(FadeIn(VGroup(lab_n, lab_m, lab_p, track)), FadeIn(val_n), FadeIn(val_m), FadeIn(bar), FadeIn(val_p), run_time=0.25)

        # 19번 뽑기: 한 장씩 꽝(회색)으로 뒤집힘
        order = [3, 17, 41, 8, 66, 25, 52, 0, 34, 59, 12, 47, 29, 63, 5, 38, 21, 55, 44]
        for i, k in enumerate(order):
            self.play(tickets[k].animate.set_fill(MISS), n.animate.set_value(i + 1), run_time=0.06, rate_func=linear)

        used = kt(f"≈ 중고 시세 {USED:,}엔", 30, INK).next_to(val_m, DOWN, buff=0.15, aligned_edge=LEFT)
        verdict = kt("19번 뽑아도 73%는 꽝", 42).move_to([right_x, -2.8, 0], aligned_edge=LEFT)
        self.play(FadeIn(used, shift=UP * 0.15), FadeIn(verdict, shift=UP * 0.15), run_time=0.3)
        self.wait(1.1)   # "19번 뽑아도 73%는 꽝"을 읽을 시간

        # 확실히 가지려면: 상자 전체
        rest = [t for j, t in enumerate(tickets) if j not in order]
        self.play(FadeOut(verdict), FadeOut(used), run_time=0.15)
        self.play(n.animate.set_value(N), *[t.animate.set_fill(MISS) for t in rest[:-1]], rest[-1].animate.set_fill(MINT),
                  run_time=0.7, rate_func=rate_functions.ease_in_out_cubic)
        last = kt("상자째 사야 확실히 나온다", 42).move_to([right_x, -2.8, 0], aligned_edge=LEFT)
        self.play(Indicate(rest[-1], color=MINT, scale_factor=1.4), FadeIn(last, shift=UP * 0.15), run_time=0.5)
        self.wait(1.0)
