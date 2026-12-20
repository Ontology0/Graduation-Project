"""KSC 2026 poster content (A1 portrait, 594 x 841 mm).

All numbers come from the submitted KSC 2026 paper
(ksc_poster/[KSC 2026] 대규모 언어모델의 지식–문맥 4-state 판독.pdf): Tables 2–3, Figure 2 and the text.
Edit text here, then run build.py. Coordinates are in millimetres from the top-left corner.

v4: includes the user's hand edits to the v2 PPTX (saved as v3).
v4 update: stability strip (⑥) removed; margins and gaps tightened, components and text enlarged for print.
v5: the user's hand edits to the v4 PPTX, plus a full-width title band with authors, e-mails and affiliation.
"""
from __future__ import annotations

from engine import ellipse, group, line, poly, rect, text

TITLE = "KSC 2026 · 지식–문맥 4-state 판독 · A1 포스터"
PAGE_W, PAGE_H = 594, 841
X0, W = 8, 578             # content area
X1 = X0 + W
PAD = 5                    # inner padding of a section card
CT = 19                    # content top offset inside a section card

# section layout (top, height) in mm
LAYOUT = {
    "analogy": (125.5, 160.5),
    "method": (289, 160),
    "setup": (452, 94),
    "results": (549, 244.5),
    "conclusion": (796.5, 35),
}

# math snippets (italic letters with sub/superscripts)
BAND = "#0c1218"          # title band colour (same as the section cards)
BAND_H = 77

Z_Q = "{i:z}{i.sub:h}{i.sup:Q}"
Z_L = "{i:z}{i.sub:h}{i.sup:L}"


# ---------------------------------------------------------------- helpers
def section(name, y, h, number, title, tag, children):
    head = [
        rect(X0, y, W, h, fill="card", line="cardline", lw=0.8, r=3, name="card"),
        text(X0 + PAD, y + 2, 24, 16.5, number, size=32, color="lime", bold=True, valign="m", name="number"),
        text(X0 + PAD + 22, y + 1.5, 470, 17, title, size=35, bold=True, valign="m", name="title"),
        text(X1 - PAD - 90, y + 2, 90, 16.5, tag, valign="m", size=19, color="muted", align="r", tracking=1.6, name="tag"),
    ]
    return group(name, [group(f"{name}/heading", head), *children])


def arrow(x1, y1, x2, y2, color="muted", lw=1.0):
    return line(x1, y1, x2, y2, color=color, lw=lw, arrow=True)


def mix(hex_a, hex_b, t):
    a = [int(hex_a[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(hex_b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(a, b))


# ---------------------------------------------------------------- header
def header():
    band = [
        rect(0, 0, PAGE_W, BAND_H, fill=BAND, name="band"),
        rect(0, BAND_H - 1.4, PAGE_W, 1.4, fill="lime", name="band-rule"),
    ]
    title = text(X0, 5, W, 38,
                 "대규모 언어모델의 어텐션 헤드를 이용한\n{lime:지식–문맥 4-state 판독}과 소량 라벨 조건에서의 성능 평가",
                 size=48, bold=True, lh=1.1, align="c", name="title-ko")
    title_en = text(X0, 43, W, 11,
                    "Reading Four Knowledge–Context States in Large Language Models with Attention Heads and Limited Labels",
                    size=25, align="c", valign="m", name="title-en")
    authors = text(X0, 54, W, 10.5,
                   "{b:박세령  ·  손현경  ·  이다영  ·  황의원   |   이화여자대학교 컴퓨터공학과}",
                   size=24, align="c", valign="m", name="authors")
    emails = text(X0, 64.5, W, 10.5,
                  "03.ryeong@ewhain.net,  bbberylll@ewhain.net,  ekdudbox@ewhain.net,  uiwon.hwang@ewha.ac.kr",
                  size=21, align="c", valign="m", name="emails")

    # KPI strip
    ky, kh = BAND_H + 3.5, 40
    kpis = [
        ("4-state 판독 Macro-F1", "0.612", "학습 122문항 · 평가 490문항 · 5회 평균", "lime"),
        ("C(문서 정오) 판독 AUROC", "0.920", "K− 질문에서도 0.893", "violet"),
        ("K(기억 정오) 판독 AUROC", "0.813", "답변 생성 없이, 같은 prefill에서", "amber"),
        ("판독 입력 차원 절감", "68.8–78.1%", "32헤드 4,096 → 7–10헤드 896–1,280", "cyan"),
    ]
    tiles = []
    tw = (W - 3 * 4) / 4
    pitch = tw + 4
    last_visible_width = 119.8  # mm from the cyan bar to the end of the detail line
    strip_left = (PAGE_W - 3 * pitch - last_visible_width) / 2
    for i, (label, value, detail, color) in enumerate(kpis):
        x = strip_left + i * pitch
        text_w = min(tw - 4, PAGE_W - X0 - x - 4.5)
        vsize = 50 if len(value) < 7 else 46
        tiles.append(group(f"kpi-{i + 1}", [
            rect(x, ky, 1.4, kh, fill=color, name="accent"),
            text(x + 4.5, ky, text_w, 12.5, label, size=26, color="muted", bold=True, align="l", valign="m", name="label"),
            text(x + 4.5, ky + 9, text_w, 23, value, size=vsize, bold=True, color=color, align="l", valign="m", lh=1.0, name="value"),
            text(x + 4.5, ky + 30.5, text_w, 10.5, detail, size=22, align="l", valign="m", name="detail"),
        ]))
    return group("00 header", [group("title band", [*band, title, title_en, authors, emails]),
                               group("kpi-strip", tiles)])


# ---------------------------------------------------------------- 01 analogy
def analogy(y, h):
    ix, iy = X0 + PAD, y + CT
    s = 1.15                                    # drawing scale
    oy = iy + 21                                # drawing origin (original drawing started at +22)

    def T(x, yy, w=0.0, hh=0.0):
        return ix + x * s, oy + (yy - 22) * s, w * s, hh * s

    def P(x, yy):
        return ix + x * s, oy + (yy - 22) * s

    ill = group("illustration", [
        rect(ix, iy, 196 * s, 17, fill="panel", line="line", lw=0.7, r=2, name="question-box"),
        text(ix + 5, iy, 44, 17, "시험 문제", size=20, color="muted", valign="m"),
        text(ix + 44, iy, 160, 17, "{b:고래는 물고기일까?}", size=27, valign="m"),
        # K memory bubble
        ellipse(*T(0, 22, 92, 38), fill="#141d25", line="amber", lw=1.0, name="K-bubble"),
        text(*T(5, 24, 20, 34), "K", size=58, bold=True, color="amber", valign="m"),
        text(*T(24, 26, 68, 32), "{amber.s20:공부한 기억}\n{b:“고래는 포유류”}", size=25, lh=1.25, valign="m"),
        ellipse(*T(70, 62, 6, 6), fill="#141d25", line="amber", lw=0.9),
        ellipse(*T(79, 70, 4, 4), fill="#141d25", line="amber", lw=0.9),
        # student (LLM)
        rect(*T(84, 64, 32, 24), fill="panel", line="lime", lw=1.0, r=5, name="student-head"),
        ellipse(*T(92, 72, 4.5, 4.5), fill="lime"),
        ellipse(*T(103.5, 72, 4.5, 4.5), fill="lime"),
        poly([P(94, 81.5), P(100, 83.5), P(106, 81.5)], line="lime", lw=0.9, closed=False),
        poly([P(87, 88), P(80, 104), P(120, 104), P(113, 88)], fill="panel", line="lime", lw=1.0, name="student-body"),
        text(*T(84, 92, 32, 10), "LLM", size=21, bold=True, color="lime", align="c", valign="m"),
        text(*T(119, 70, 18, 24), "?", size=54, bold=True, color="muted", align="c", valign="m"),
        # C cheat sheet
        rect(*T(138, 24, 58, 72), fill="#141d25", line="violet", lw=1.0, r=2, name="C-sheet"),
        text(*T(142, 26, 18, 22), "C", size=54, bold=True, color="violet", valign="m"),
        text(*T(158, 27, 38, 20), "시험장\n치팅시트", size=20, color="violet", lh=1.15, valign="m"),
        text(*T(142, 50, 54, 26), "“고래는\n물고기”", size=28, bold=True, lh=1.2),
        line(*P(143, 82), *P(190, 82), color="line", lw=1.0),
        line(*P(143, 89), *P(178, 89), color="line", lw=1.0),
        # desk
        rect(*T(54, 104, 142, 4), fill="grid", name="desk"),
        text(*T(0, 71, 74, 32), "{muted.s21:정답} {lime.b:포유류}\n{muted.s21:기억 ✓ · 치팅시트 ✗}", size=28, lh=1.25),
    ])
    # right: 2x2 analogy grid
    gx, gy = ix + 196 * s + 6, iy
    gw, gh = X1 - PAD - gx, h - CT - 22
    hw, hh = 32, 12             # header column width / header row height
    cw, ch = (gw - hw - 6) / 2, (gh - hh - 6) / 2
    heads = [
        text(gx + hw + 3, gy, cw, hh, "{amber.b:기억이 맞음  K+}", size=26, align="c", valign="m"),
        text(gx + hw + 6 + cw, gy, cw, hh, "{amber.b:기억이 틀림  K−}", size=26, align="c", valign="m"),
        text(gx, gy + hh + 3, hw, ch, "{violet.b:치팅시트\n맞음\nC+}", size=23, align="c", valign="m", lh=1.3),
        text(gx, gy + hh + 6 + ch, hw, ch, "{violet.b:치팅시트\n틀림\nC−}", size=23, align="c", valign="m", lh=1.3),
    ]
    cells_spec = [
        (0, 0, "K+C+", "공부도 했고, 치팅시트도 맞다", "어느 쪽을 따라도 정답", "n = 362", False),
        (1, 0, "K−C+", "공부는 못 했지만, 치팅시트가 맞다", "{violet:문맥}을 활용해야 한다", "n = 250", True),
        (0, 1, "K+C−", "공부는 했는데, 치팅시트가 틀렸다", "{amber:기억}을 지키고 문맥을 경계", "n = 362", True),
        (1, 1, "K−C−", "공부도 못 했고, 치팅시트도 틀렸다", "답을 보류할 필요가 있다", "n = 250", False),
    ]
    cells = []
    for cx_i, cy_i, code, story, action, n, target in cells_spec:
        x = gx + hw + 3 + cx_i * (cw + 3)
        yy = gy + hh + 3 + cy_i * (ch + 3)
        border, bg, lw = ("lime", "limebg", 1.2) if target else ("line", "panel", 0.7)
        parts = [rect(x, yy, cw, ch, fill=bg, line=border, lw=lw, r=1.5, name="cell")]
        if target:
            parts.append(rect(x + 5, yy + 4, 35, 11, fill="lime", r=1, name="pill"))
            parts.append(text(x + 5, yy + 4, 35, 11, "{black.b:충돌 상황}", size=20, align="c", valign="m"))
        parts += [
            text(x + cw - 80, yy + 4, 75, 11, f"{{b:{code}}}  {{muted.s21:{n}}}", size=26, color="white", align="r", valign="m"),
            text(x + 5, yy + 18, cw - 10, 12, story, valign="m", size=24, color="muted", name="story"),
            text(x + 5, yy + 32, cw - 10, 15, action, size=30, bold=True, valign="m", name="action"),
        ]
        cells.append(group(f"cell {code}", parts))

    why = group("why-4state", [
        rect(X0 + PAD, y + h - 18, W - 2 * PAD, 13.5, fill="panel", name="bg"),
        rect(X0 + PAD, y + h - 18, 1.4, 13.5, fill="lime", name="accent"),
        text(X0 + PAD + 5, y + h - 18, W - 2 * PAD - 7, 13.5,
             "{lime.b:왜 4-state?}  충돌 여부(K≠C)만으로는 {b:K+C−}/{b:K−C+}를, 정보원 선택만으로는 {b:K+C+}/{b:K−C−}를 구분 못 한다"
             " → {lime.b:두 정보원의 정오를 각각} 판독",
             size=24, valign="m", name="text"),
    ])
    return section("01 analogy", y, h, "1", "시험장의 학생: 공부한 기억도, 치팅시트도 틀릴 수 있다", "MOTIVATION", [
        ill, group("4-state grid", [*heads, *cells]), why,
    ])


# ---------------------------------------------------------------- 02 method
def method(y, h):
    py = y + CT
    ph = 68
    mid = py + ph / 2
    pipe = []
    # input
    ix, iw = X0 + PAD, 84
    pipe += [
        rect(ix, py, iw, ph, fill="panel", line="line", lw=0.7, r=2),
        text(ix, py, iw, ph, "{b:질문} → {violet:문맥 C}\n→ 응답 지시\n{muted.s19:C+ 정답 포함 / C− 치환}", size=26,
             align="c", valign="m", lh=1.3),
        arrow(ix + iw + 1.5, mid, ix + iw + 10, mid),
    ]
    # model with layers
    mx, mw = ix + iw + 12, 146
    pipe += [
        rect(mx, py, mw, ph, fill="panel", line="line", lw=0.7, r=2.5),
        text(mx, py + 2, mw, 10, "Llama-3.1-8B-Instruct · prefill", size=23, color="muted", align="c"),
    ]
    layers = [("L0", "dark", "muted"), ("···", None, "muted"), ("L12", "dark", "muted"), ("L13", "lime", "black"),
              ("L14", "dark", "dim"), ("···", None, "dim"), ("L31", "dark", "dim")]
    widths = [18 if lab != "···" else 9 for lab, _, _ in layers]
    widths[3] = 24
    lx = mx + (mw - sum(widths) - 2.4 * 6) / 2
    for (label, fill, color), wdt in zip(layers, widths):
        hgt = 22 if label == "L13" else 17
        lyc = py + 26
        if fill:
            pipe.append(rect(lx, lyc - hgt / 2, wdt, hgt, fill=fill, r=hgt / 2))
        pipe.append(text(lx, lyc - hgt / 2, wdt, hgt, label, size=21 if label == "L13" else 18, bold=label == "L13",
                         color=color, align="c", valign="m"))
        lx += wdt + 2.4
    pipe += [
        text(mx, py + 41, mw, 22, "{lime:L13(14번째 블록)에서 읽기}\n{muted:LLM 가중치 고정 · 답변 생성 전}", size=22,
             align="c", lh=1.25),
        arrow(mx + mw + 1.5, mid, mx + mw + 10, mid),
    ]
    # heads grid
    hx, hw_ = mx + mw + 12, 110
    pipe += [
        rect(hx, py, hw_, ph, fill="panel", line="line", lw=0.7, r=2.5),
        text(hx, py + 2, hw_, 10, "어텐션 헤드 32개 × 128차원", size=22, color="muted", align="c"),
    ]
    for row in range(4):
        for c in range(8):
            cx, cy = hx + 13 + c * 12, py + 18 + row * 9.4
            hid = row * 8 + c
            sel = hid in (3, 10, 19, 20, 7, 26, 14)  # schematic selection
            pipe.append(ellipse(cx - 3.2, cy - 3.2, 6.4, 6.4, fill="lime" if sel else "line"))
    pipe += [
        text(hx, py + 55, hw_, 11, "{lime:●} 역할별 선택 7–10개 {muted:(예시)}", size=22, align="c", valign="m"),
        arrow(hx + hw_ + 1.5, mid, hx + hw_ + 10, mid),
    ]
    # concat + LR
    rx, rw = hx + hw_ + 12, 94
    pipe += [
        rect(rx, py, rw, ph, fill="lime", r=2.5),
        text(rx, py, rw, ph,
             "{s27.b:연결 → 표준화 → LR}\n{ink.i:x}{ink.i.sub:S}{ink: ∈ ℝ}{ink.sup:128·|S|}\n{ink:896–1,280차원}", size=25,
             color="black", align="c", valign="m", lh=1.4),
        arrow(rx + rw + 1.5, mid, rx + rw + 10, mid),
    ]
    # outputs
    ox = rx + rw + 12
    ow = X1 - PAD - ox
    bw = (ow - 3) / 2
    for i, (code, hl) in enumerate([("K+C+", False), ("K−C+", True), ("K+C−", True), ("K−C−", False)]):
        bx = ox + (i % 2) * (bw + 3)
        by = py + (i // 2) * 26
        pipe.append(rect(bx, by, bw, 23, fill="limebg" if hl else "dark", line="lime" if hl else None, lw=0.9, r=1.5))
        pipe.append(text(bx, by, bw, 23, code, size=25, bold=True, color="lime" if hl else "muted", align="c", valign="m"))
    pipe.append(text(ox - 4, py + 54, ow + 8, 12, "4-state 확률", size=21, align="c", valign="m"))

    # role cards
    ry = py + ph + 4
    rh = y + h - PAD - ry
    roles = [
        ("Memory  M", "amber", "목표 라벨  K",
         "질문 끝 벡터의 크기\n‖" + Z_Q + "‖{sub:2}"),
        ("Context  T", "violet", "목표 라벨  C",
         "마지막 query의\n문맥 토큰 어텐션 질량"),
        ("Conflict  X", "pink", "목표 라벨  K≠C",
         "질문 끝 → 프롬프트 끝 상대 변화량\n{i:r}{i.sub:h} = ‖" + Z_L + " − " + Z_Q + "‖{sub:2} / max(‖" + Z_Q + "‖{sub:2}, 10{sup:−8})"),
    ]
    widths = [100, 100, 154]
    cards = []
    x = X0 + PAD
    for (name, color, target, scalar), wdt in zip(roles, widths):
        cards.append(group(f"role {name.split()[0]}", [
            rect(x, ry, wdt, rh, fill="panel", line=color, lw=0.9, r=2),
            text(x + 4.5, ry + 4.5, wdt - 9, 12, f"{{{color}.b:{name}}}", size=27, valign="m"),
            text(x + 4.5, ry + 19, wdt - 9, 11, target, size=24, color="muted"),
            text(x + 4.5, ry + 32, wdt - 9, rh - 33, scalar, size=24, lh=1.4),
        ]))
        x += wdt + 3
    rule_w = X1 - PAD - x
    cards.append(group("selection rule", [
        rect(x, ry, rule_w, rh, fill="limebg", line="lime", lw=0.9, r=2),
        text(x + 4.5, ry + 4.5, rule_w - 9, 12, "{lime.b:선별 → 판독}", size=27, valign="m"),
        text(x + 4.5, ry + 19, rule_w - 4.5, rh - 19.5,
             "{i:s}{i.sub:h} = max(AUROC, 1 − AUROC)로 역할별 {b:상위 4개}\n합집합 S의 {b:프롬프트 끝 벡터} 연결 → L2 다중 클래스 LR\n"
             "{muted.s21:선별·표준화·LR은 학습 질문으로만 · 평가 시 고정}\n"
             "{muted.s21:K+ 확률 = K+ 두 상태의 확률 합 (C+도 동일)}",
             size=21, lh=1.19),
    ]))
    return section("02 method", y, h, "2", "답변 생성 전, 어텐션 헤드 표현에서 4-state를 읽는다", "METHOD", [
        group("pipeline", pipe), group("role-based head selection", cards),
    ])


# ---------------------------------------------------------------- 03 setup
def setup(y, h):
    cy = y + CT
    chh = h - CT - PAD
    c1w = 186
    c2w = W - 2 * PAD - c1w - 3
    x1 = X0 + PAD
    x2 = x1 + c1w + 3
    body = 26
    oy = 2.5                    # push card content down so it sits centred in the card
    data = group("data", [
        rect(x1, cy, c1w, chh, fill="panel", r=2),
        text(x1 + 4.5, cy + oy + 2, c1w - 9, 13, "{b:데이터} {muted.s22:PopQA 기반}", size=29, valign="m"),
        text(x1 + 4.5, cy + oy + 17, c1w - 9, chh - 18,
             "{b:질문 612개} × 문맥 2개 = {b:입력 1,224개}\n"
             "C+: 정답이 든 Wikipedia 문맥\n"
             "C−: 정답을 다른 답으로 치환\n"
             "{amber.b:K+ 362문항}   ·   {amber.b:K− 250문항}",
             size=body, lh=1.26),
    ])
    # splits
    split_parts = [
        rect(x2, cy, c2w, chh, fill="panel", r=2),
        text(x2 + 4.5, cy + oy + 2, c2w - 9, 13, "{b:평가 분할} {muted.s22:5회 반복}", size=29, valign="m"),
    ]
    lab = 32
    bx, bw = x2 + 4.5 + lab, c2w - 9 - lab
    rows = [
        ("평가 A", [(122, "lime", "학습 122"), (490, "cyan", "평가 490")]),
        ("평가 B", [(122, "lime", "학습 122"), (368, "#6f8a3a", "(80% 학습 시 +368)"), (122, "cyan", "평가 122")]),
    ]
    for i, (label, segs) in enumerate(rows):
        yy = cy + oy + 17 + i * 18
        split_parts.append(text(x2 + 4.5, yy, lab, 15, label, size=body, bold=True, valign="m"))
        sx = bx
        for n, color, seg_label in segs:
            sw = bw * n / 612
            split_parts.append(rect(sx, yy, sw - 0.8, 15, fill=color, r=1))
            split_parts.append(text(sx, yy, sw - 0.8, 15, seg_label, size=24, bold=color in ("lime", "cyan"),
                                    align="c", valign="m", color="black" if color in ("lime", "cyan") else "white"))
            sx += sw
    split_parts.append(text(x2 + 4.5, cy + oy + 54, c2w - 9, 12, "평가 A는 {lime.b:20% 라벨}로 학습하고, 평가 B는 학습 비율 20%와 80%를 비교", size=23, valign="m"))
    return section("03 setup", y, h, "3", "데이터와 평가 설정", "SETUP", [data, group("splits", split_parts)])


# ---------------------------------------------------------------- 04 results
def results(y, h):
    top = y + CT
    x_l = X0 + PAD
    full = W - 2 * PAD

    # ---- row 1: (a) Macro-F1 dot plot across the full width, Table 2
    a = [text(x_l, top, 240, 12, "{lime.b:①} {b:Macro-F1} {white.s20:평가 A · 5회 평균 ± 표준편차 · 축 0.56부터}",
              size=27, valign="m"),
         text(x_l + 250, top, 152, 12, "{white:●} λ=10 고정    {cyan:●} 내부 CV", size=21, align="r", valign="m")]
    rows = [("역할별 7–10헤드", 0.6123, 0.0121, 0.6165, 0.0152, True),
            ("전체 32헤드", 0.6129, 0.0115, 0.6169, 0.0140, False),
            ("블록 출력", 0.5883, 0.0148, 0.5889, 0.0224, False),
            ("무작위 동일 수", 0.5961, 0.0086, 0.6011, 0.0154, False)]
    ax0, ax1, vmin, vmax = x_l + 92, x_l + 356, 0.56, 0.64
    sx = lambda v: ax0 + (v - vmin) / (vmax - vmin) * (ax1 - ax0)
    py0 = top + 14
    for t in (0.56, 0.58, 0.60, 0.62, 0.64):
        a.append(line(sx(t), py0, sx(t), py0 + 70, color="line", lw=0.5))
        a.append(text(sx(t) - 13, py0 + 70.5, 26, 10, f"{t:.2f}", size=21, color="white", align="c"))

    for i, (label, m1, s1, m2, s2, hl) in enumerate(rows):
        yy = py0 + 4 + i * 17.5
        a.append(text(x_l, yy - 4, 90, 16, label, size=24, bold=hl, color="lime" if hl else "white", valign="m"))
        for off, m, s, color in ((-3.2, m1, s1, "white"), (3.2, m2, s2, "cyan")):
            if hl and color == "white":
                color = "lime"
            a.append(line(sx(m - s), yy + 4 + off, sx(m + s), yy + 4 + off, color=color, lw=1.3))
            a.append(ellipse(sx(m) - 2.4, yy + 4 + off - 2.4, 4.8, 4.8, fill=color))
        a.append(text(ax1 + 2, yy - 4.5, 44, 17, f"{m1:.4f}\n{{cyan:{m2:.4f}}}", size=21, align="r", lh=1.08,
                      valign="m", bold=hl))
    tx = ax1 + 54
    a.append(rect(tx - 4, py0, x_l + full - tx + 4, 80, fill="panel", r=2))
    a.append(text(tx + 2, py0 + 3, 150, 13, "{lime.b:②} {b:Macro-F1 차이} {muted.s21:λ=10 고정}", size=27, valign="m"))
    a.append(text(tx + 2, py0 + 16, x_l + full - tx - 5, 62,
                  "{lime.b.s26:7–10헤드와 블록 출력 비교}\n+0.0245   95% CI [0.0126, 0.0367]\n{s8: }\n"
                  "{lime.b.s26:7–10헤드와 전체 32헤드 비교}\n−0.0006   95% CI [−0.0120, 0.0108]",
                  size=22, lh=1.27, valign="m", name="f1-takeaway"))

    # ---- row 2: (c) dimensions | (d) AUROC | (e) confusion matrix
    ry = top + 101
    rbot = y + h - PAD
    sep = [line(x_l, ry - 3, x_l + full, ry - 3, color="line", lw=0.5)]
    w3, w4 = 96, 252
    x3, x4 = x_l, x_l + w3 + 8
    x5 = x4 + w4 + 8
    w5 = x_l + full - x5
    sep += [line(x4 - 4, ry, x4 - 4, rbot, color="line", lw=0.5), line(x5 - 4, ry, x5 - 4, rbot, color="line", lw=0.5)]

    # (c) dimension reduction
    c = [text(x3, ry, w3, 12, "{lime.b:③} {b:판독 입력 차원}", size=27, valign="m")]
    yy = ry + 17
    c.append(text(x3, yy, w3, 10, "전체 32헤드 / 블록", size=21, valign="m"))
    c.append(rect(x3, yy + 11, w3, 11, fill="white"))
    c.append(text(x3, yy + 11, w3 - 2, 11, "4,096", size=21, bold=True, color="black", align="r", valign="m"))
    yy = ry + 45
    c.append(text(x3, yy, w3, 10, "역할별 7–10헤드", size=21, bold=True, color="lime", valign="m"))
    c.append(rect(x3, yy + 11, w3 * 896 / 4096, 11, fill="lime"))
    c.append(rect(x3 + w3 * 896 / 4096, yy + 11, w3 * 384 / 4096, 11, fill="#6f8a3a"))
    c.append(text(x3 + w3 * 1280 / 4096 + 2, yy + 11, w3 * 0.68, 11, "896–1,280", size=21, bold=True, color="lime",
                  valign="m"))
    c.append(text(x3, ry + 74, w3, 15, "{lime.b:68.8–78.1% 절감}", size=30, valign="m"))
    c.append(text(x3, ry + 90, w3, 27, "Macro-F1은 32헤드와\n비슷 (차이 −0.0006)", size=21, lh=1.3, valign="m"))

    # (d) AUROC table
    d = [text(x4, ry, w4, 12, "{lime.b:④} {b:K/C 판독 AUROC}", size=27, valign="m")]
    cols = ["K", "C", "K−에서 C"]
    groups = [
        ("모델 내부 표현", [("역할별 7–10헤드", (0.8134, 0.9200, 0.8934), True),
                         ("전체 32헤드", (0.8133, 0.9162, 0.8839), False),
                         ("블록 출력", (0.8110, 0.8972, 0.8588), False)]),
        ("문맥 글자만 (TF-IDF)", [("word 단위", (None, 0.5160, 0.5018), False),
                               ("char 단위", (None, 0.5242, 0.5046), False)]),
    ]
    tl = 76
    tx0 = x4 + tl
    cwid = (w4 - tl) / 3
    yy = ry + 14
    rh_ = (rbot - yy - 2 * 10.5 - 3 - 10) / 5
    for gi, (gname, rows_) in enumerate(groups):
        if gi:
            yy += 1.5
            d.append(line(x4, yy, x4 + w4, yy, color="line", lw=0.5))
            yy += 1.5
        d.append(text(x4 + 1, yy, tl - 1, 10, gname, size=21, color="white", bold=True, valign="m"))
        if gi == 0:
            for j, name in enumerate(cols):
                d.append(text(tx0 + j * cwid, yy, cwid, 10, name, size=22, color="white", align="c", bold=True, valign="m"))
        yy += 10.5
        for label, vals, hl in rows_:
            if hl:
                d.append(rect(x4, yy, w4, rh_ - 0.5, fill="limebg", r=1))
            d.append(text(x4 + 1, yy, tl - 1, rh_ - 0.5, label, size=21, bold=hl, color="lime" if hl else "white",
                          valign="m"))
            for j, v in enumerate(vals):
                cx = tx0 + j * cwid
                if v is None:
                    d.append(text(cx, yy, cwid, rh_ - 0.5, "—", size=21, color="white", align="c", valign="m"))
                    continue
                barw = (cwid - 34) * max(0.0, (v - 0.5) / 0.5)
                color = ["amber", "violet", "violet"][j]
                d.append(rect(cx + (2 if j == 0 else 3), yy + 4.5, max(barw, 0.8), 5.5, fill=color))
                d.append(text(cx + cwid - 34, yy, 32, rh_ - 0.5, f"{v:.4f}", size=21, align="r", valign="m",
                              bold=hl, color="white"))
            yy += rh_
    d.append(text(x4, yy + 0.5, w4, 9.5, "막대는 0.5(무작위)부터", size=19, color="white", valign="m"))

    # (e) confusion matrix, Figure 2
    e = [text(x5, ry, w5, 12, "{lime.b:⑤} {b:4-state 혼동행렬} {white.s19:20% 라벨}", size=27, valign="m")]
    order = ["K+C+", "K+C−", "K−C−", "K−C+"]
    cm = [[71.9, 8.0, 2.1, 18.0],
          [13.0, 63.9, 17.1, 6.1],
          [6.2, 25.3, 55.6, 13.0],
          [25.7, 6.3, 14.2, 53.9]]
    cell = 21
    mx0 = x5 + 30
    my0 = ry + 13 + (rbot - ry - 13 - (4 * cell + 18)) / 2
    for i in range(4):
        e.append(text(x5, my0 + i * cell, 28.5, cell, order[i], size=21, bold=True, align="r", valign="m"))
        for j in range(4):
            v = cm[i][j]
            base = "#cdff5f" if i == j else "#ff7aa9"
            fill = mix("#10171e", base, min(1.0, v / 75) * (0.85 if i == j else 0.9))
            hl = (i == 3 and j == 0)
            e.append(rect(mx0 + j * cell, my0 + i * cell, cell - 0.8, cell - 0.8, fill=fill,
                          line="pink" if hl else None, lw=1.0))
            dark_text = (i == j and v > 45)
            e.append(text(mx0 + j * cell, my0 + i * cell, cell - 0.8, cell - 0.8, f"{v:.1f}", size=21,
                          bold=i == j or hl, color="black" if dark_text else "white", align="c", valign="m"))
    for j in range(4):
        e.append(text(mx0 + j * cell - 1.5, my0 + 4 * cell + 0.5, cell + 2.2, 8.5, order[j], size=19, color="white",
                      align="c"))
    e.append(text(mx0, my0 + 4 * cell + 9, 4 * cell, 9, "행 = 실제 · 열 = 예측 (%)", size=18, color="white", align="c"))
    nx = mx0 + 4 * cell + 9.4
    e.append(text(nx, my0, x5 + w5 - nx, 4 * cell + 16,
                  "{pink.b.s25:K−C+의 25.7%가\nK+C+로 오분류}\n"
                  "{s6: }\n"
                  "문맥이 맞으면\n기억도 맞다고\n읽는 경향\n"
                  "{s6: }\n"
                  "F1 최저: K−C+ 0.533",
                  size=23, lh=1.28, align="l", valign="m", name="cm-takeaway"))

    return section("04 results", y, h, "4", "결과: 적은 헤드·적은 라벨로도 4-state를 읽는다", "RESULTS", [
        group("a macro-f1", a), group("row separators", sep), group("c dimensions", c),
        group("d auroc", d), group("e confusion matrix", e),
    ])


# ---------------------------------------------------------------- 05 conclusion
def conclusion(y, h):
    return group("05 conclusion", [
        rect(X0, y, W, h, fill="black", line="lime", lw=0.9, r=3, name="frame"),
        text(X0 + PAD, y + 2.5, 300, 9, "CONCLUSION", size=20, color="lime", tracking=1),
        text(X0 + PAD, y + 10.5, W - 2 * PAD, 13,
             "답변 생성 전 한 번의 prefill에서 {lime:7–10개 헤드}로 지식과 문맥의 네 상태를 선형 판독할 수 있다.",
             size=31, bold=True, valign="m", name="takeaway"),
        text(X0 + PAD, y + 24, W - 2 * PAD, 10,
             "{muted:후속} 탐색에 쓰지 않은 데이터에서 재검증 · 4-state를 조건 신호로 쓰는 가중치 고정 추론 시점 개입",
             size=24, valign="m", name="next"),
    ])


# ---------------------------------------------------------------- acknowledgment (paper p.1 footnote)
def acknowledgment():
    return group("06 acknowledgment", [
        text(X0, 833, W, 7,
             "본 연구는 과학기술정보통신부 및 정보통신기획평가원의 생성AI 선도인재양성사업 연구 결과로 수행되었음"
             "(IITP-2026-RS-2026-25546026)",
             size=16, align="c", valign="m", name="acknowledgment"),
    ])


def build():
    return [
        header(),
        analogy(*LAYOUT["analogy"]),
        method(*LAYOUT["method"]),
        setup(*LAYOUT["setup"]),
        results(*LAYOUT["results"]),
        conclusion(*LAYOUT["conclusion"]),
        acknowledgment(),
    ]
