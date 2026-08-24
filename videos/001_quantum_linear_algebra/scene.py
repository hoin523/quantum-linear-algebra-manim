from __future__ import annotations

import math
import sys
from pathlib import Path

from manim import (
    BLUE_B,
    DOWN,
    GREEN_B,
    LEFT,
    ORIGIN,
    RED_B,
    RIGHT,
    UP,
    YELLOW,
    Arrow,
    Circle,
    Create,
    FadeIn,
    FadeOut,
    GrowArrow,
    Indicate,
    LaggedStart,
    Line,
    NumberPlane,
    Rectangle,
    ReplacementTransform,
    Scene,
    Text,
    Transform,
    VGroup,
    Write,
)


PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(PROJECT_ROOT / "src"))

from qm_viz.quantum import H_GATE, apply_gate, measurement_probabilities, probability_label  # noqa: E402


FONT = "Apple SD Gothic Neo"
BG = "#0f172a"
FG = "#e5e7eb"
MUTED = "#94a3b8"
CYAN = "#22d3ee"
PINK = "#fb7185"
GREEN = "#34d399"

# 테스트 입니다
class QuantumLinearAlgebraIntro(Scene):
    def construct(self):
        self.camera.background_color = BG
        self.show_title()
        self.show_basis()
        self.show_superposition()
        self.show_probabilities()
        self.show_gate_as_matrix()
        self.show_measurement()
        self.show_summary()

    def txt(self, content: str, size: int = 34, color: str = FG) -> Text:
        return Text(content, font=FONT, font_size=size, color=color)

    def show_title(self):
        title = self.txt("양자역학을", 54, FG)
        subtitle = self.txt("선형대수로 직관화하기", 54, CYAN)
        stack = VGroup(title, subtitle).arrange(DOWN, buff=0.22)
        tagline = self.txt("상태는 벡터, 측정은 투영, 변화는 행렬", 28, MUTED)
        tagline.next_to(stack, DOWN, buff=0.55)

        self.play(Write(title), run_time=0.8)
        self.play(Write(subtitle), run_time=0.8)
        self.play(FadeIn(tagline, shift=UP * 0.2))
        self.wait(1.4)
        self.play(FadeOut(stack), FadeOut(tagline))

    def show_basis(self):
        header = self.txt("큐비트의 기준벡터", 40).to_edge(UP)
        plane = self.make_plane()
        origin = plane.c2p(0, 0)
        ket_zero = Arrow(origin, plane.c2p(1, 0), buff=0, color=BLUE_B, stroke_width=8)
        ket_one = Arrow(origin, plane.c2p(0, 1), buff=0, color=GREEN_B, stroke_width=8)
        zero_label = self.txt("|0>", 32, BLUE_B).next_to(ket_zero.get_end(), RIGHT)
        one_label = self.txt("|1>", 32, GREEN_B).next_to(ket_one.get_end(), UP)

        note = self.txt("선형대수의 e1, e2처럼\n양자역학은 |0>, |1>를 기준으로 잡습니다.", 28, MUTED)
        note.to_edge(RIGHT).shift(UP * 0.4)

        self.play(Write(header))
        self.play(Create(plane), GrowArrow(ket_zero), GrowArrow(ket_one))
        self.play(FadeIn(zero_label), FadeIn(one_label), FadeIn(note, shift=LEFT * 0.2))
        self.wait(1.6)
        self.play(FadeOut(VGroup(header, plane, ket_zero, ket_one, zero_label, one_label, note)))

    def show_superposition(self):
        header = self.txt("중첩은 선형결합입니다", 40).to_edge(UP)
        plane = self.make_plane().to_edge(LEFT, buff=1.0)
        origin = plane.c2p(0, 0)
        alpha = 1 / math.sqrt(2)
        beta = 1 / math.sqrt(2)

        state_arrow = Arrow(origin, plane.c2p(alpha, beta), buff=0, color=CYAN, stroke_width=9)
        x_component = Line(origin, plane.c2p(alpha, 0), color=BLUE_B, stroke_width=6)
        y_component = Line(plane.c2p(alpha, 0), plane.c2p(alpha, beta), color=GREEN_B, stroke_width=6)
        equation = self.txt("|psi> = alpha|0> + beta|1>", 34, FG).to_edge(RIGHT).shift(UP * 1.1)
        alpha_text = self.txt("alpha: |0> 방향의 좌표", 27, BLUE_B).next_to(equation, DOWN, buff=0.45)
        beta_text = self.txt("beta: |1> 방향의 좌표", 27, GREEN_B).next_to(alpha_text, DOWN, buff=0.2)
        state_text = self.txt("상태 하나 = 화살표 하나", 31, CYAN).next_to(beta_text, DOWN, buff=0.55)

        self.play(Write(header), Create(plane))
        self.play(GrowArrow(state_arrow))
        self.play(Create(x_component), Create(y_component))
        self.play(Write(equation))
        self.play(FadeIn(alpha_text), FadeIn(beta_text), FadeIn(state_text))
        self.wait(1.8)
        self.play(
            FadeOut(VGroup(header, plane, state_arrow, x_component, y_component, equation, alpha_text, beta_text, state_text))
        )

    def show_probabilities(self):
        header = self.txt("측정 확률은 좌표 길이의 제곱", 39).to_edge(UP)
        state = [1 / math.sqrt(2), 1j / math.sqrt(2)]
        p0, p1 = measurement_probabilities(state)

        equation = self.txt("|psi> = alpha|0> + beta|1>", 34, FG).shift(UP * 1.6)
        rule = self.txt("P(0)=|alpha|²    P(1)=|beta|²", 34, YELLOW).next_to(equation, DOWN, buff=0.45)
        bars = VGroup(
            self.probability_bar("|0>", p0, BLUE_B),
            self.probability_bar("|1>", p1, GREEN_B),
        ).arrange(DOWN, buff=0.45)
        bars.next_to(rule, DOWN, buff=0.65)

        unit = self.txt("|alpha|² + |beta|² = 1", 31, MUTED).next_to(bars, DOWN, buff=0.55)

        self.play(Write(header), Write(equation))
        self.play(Write(rule))
        self.play(LaggedStart(*[FadeIn(bar, shift=UP * 0.2) for bar in bars], lag_ratio=0.2))
        self.play(Indicate(unit, color=YELLOW), FadeIn(unit))
        self.wait(1.6)
        self.play(FadeOut(VGroup(header, equation, rule, bars, unit)))

    def show_gate_as_matrix(self):
        header = self.txt("양자 게이트는 행렬입니다", 40).to_edge(UP)
        plane = self.make_plane().to_edge(LEFT, buff=1.0)
        origin = plane.c2p(0, 0)
        zero_arrow = Arrow(origin, plane.c2p(1, 0), buff=0, color=BLUE_B, stroke_width=9)
        h_state = apply_gate(H_GATE, [1, 0])
        h_arrow = Arrow(
            origin,
            plane.c2p(h_state[0].real, h_state[1].real),
            buff=0,
            color=CYAN,
            stroke_width=9,
        )

        matrix = self.txt("H = 1/sqrt(2) [[1, 1], [1, -1]]", 29, GREEN).to_edge(RIGHT).shift(UP * 1.0)
        before = self.txt("입력: |0>", 29, BLUE_B).next_to(matrix, DOWN, buff=0.5)
        after = self.txt("출력: (|0> + |1>) / sqrt(2)", 29, CYAN).next_to(before, DOWN, buff=0.25)
        caption = self.txt("행렬은 상태벡터를\n새로운 상태벡터로 보냅니다.", 29, MUTED)
        caption.next_to(after, DOWN, buff=0.6)

        self.play(Write(header), Create(plane), GrowArrow(zero_arrow))
        self.play(FadeIn(matrix), FadeIn(before))
        self.play(Transform(zero_arrow, h_arrow), FadeIn(after), run_time=1.2)
        self.play(FadeIn(caption))
        self.wait(1.7)
        self.play(FadeOut(VGroup(header, plane, zero_arrow, matrix, before, after, caption)))

    def show_measurement(self):
        header = self.txt("측정은 기준축으로 투영하는 사건", 39).to_edge(UP)
        plane = self.make_plane().to_edge(LEFT, buff=1.0)
        origin = plane.c2p(0, 0)
        diagonal = Arrow(origin, plane.c2p(0.72, 0.72), buff=0, color=CYAN, stroke_width=9)
        projected = Arrow(origin, plane.c2p(1, 0), buff=0, color=RED_B, stroke_width=9)
        projection_line = Line(plane.c2p(0.72, 0.72), plane.c2p(0.72, 0), color=YELLOW, stroke_width=4)

        before = self.txt("측정 전: 하나의 상태벡터", 30, CYAN).to_edge(RIGHT).shift(UP * 1.0)
        after = self.txt("측정 후: |0> 또는 |1>", 30, RED_B).next_to(before, DOWN, buff=0.35)
        caveat = self.txt("엄밀히는 연산자와 고유벡터로 말하지만,\n첫 직관은 '투영'이면 충분합니다.", 23, MUTED)
        caveat.next_to(after, DOWN, buff=0.55)

        self.play(Write(header), Create(plane), GrowArrow(diagonal), FadeIn(before))
        self.play(Create(projection_line), run_time=0.7)
        self.play(ReplacementTransform(diagonal, projected), FadeIn(after), run_time=1.0)
        self.play(FadeIn(caveat))
        self.wait(1.8)
        self.play(FadeOut(VGroup(header, plane, projected, projection_line, before, after, caveat)))

    def show_summary(self):
        header = self.txt("양자역학 사전", 42, FG).to_edge(UP)
        rows = VGroup(
            self.dictionary_row("상태", "벡터", CYAN),
            self.dictionary_row("중첩", "기준벡터의 선형결합", BLUE_B),
            self.dictionary_row("확률", "좌표 길이의 제곱", YELLOW),
            self.dictionary_row("게이트", "행렬", GREEN),
            self.dictionary_row("측정", "투영", RED_B),
        ).arrange(DOWN, buff=0.28, aligned_edge=LEFT)
        rows.move_to(ORIGIN)

        next_video = self.txt("다음: 복소수 위상은 어떻게 간섭을 만들까?", 29, MUTED)
        next_video.to_edge(DOWN)

        self.play(Write(header))
        for row in rows:
            self.play(FadeIn(row, shift=UP * 0.12), run_time=0.35)
        self.play(FadeIn(next_video))
        self.wait(2.0)
        self.play(FadeOut(VGroup(header, rows, next_video)))

    def make_plane(self):
        return NumberPlane(
            x_range=[-0.25, 1.25, 0.5],
            y_range=[-0.25, 1.25, 0.5],
            x_length=4.5,
            y_length=4.5,
            background_line_style={"stroke_color": "#334155", "stroke_width": 1},
            axis_config={"stroke_color": "#64748b", "stroke_width": 3},
        )

    def probability_bar(self, label: str, probability: float, color: str) -> VGroup:
        label_text = self.txt(label, 30, color)
        shell = Rectangle(width=3.0, height=0.38, stroke_color=MUTED, stroke_width=2)
        fill = Rectangle(
            width=3.0 * probability,
            height=0.38,
            stroke_width=0,
            fill_color=color,
            fill_opacity=0.85,
        )
        fill.align_to(shell, LEFT)
        value = self.txt(probability_label(probability), 27, FG)
        value.next_to(shell, RIGHT, buff=0.25)
        return VGroup(label_text, shell, fill, value).arrange(RIGHT, buff=0.25)

    def dictionary_row(self, left: str, right: str, color: str) -> VGroup:
        left_text = self.txt(left, 31, color)
        arrow = self.txt("->", 31, MUTED)
        right_text = self.txt(right, 31, FG)
        row = VGroup(left_text, arrow, right_text).arrange(RIGHT, buff=0.35)
        row.add(Circle(radius=0.05, color=color, fill_opacity=1).next_to(left_text, LEFT, buff=0.18))
        return row
