"""KSC 2026 poster content (A1 portrait, 594 x 841 mm).

All numbers come from the submitted KSC 2026 paper
(ksc_poster/[KSC 2026] 대규모 언어모델의 지식–문맥 4-state 판독.pdf): Tables 2–3, Figure 2 and the text.
Edit text here, then run build.py. Coordinates are in millimetres from the top-left corner.

v4: includes the user's hand edits to the v2 PPTX (saved as v3).
"""
from __future__ import annotations

from engine import ellipse, group, line, poly, rect, text

TITLE = "KSC 2026 · 지식–문맥 4-state 판독 · A1 포스터"
PAGE_W, PAGE_H = 594, 841
X0, W = 14, 566            # content area
X1 = X0 + W
PAD = 6                    # inner padding of a section card

# section layout (top, height) in mm
LAYOUT = {
    "analogy": (120, 158),
    "method": (282, 150),
    "setup": (436, 86),
    "results": (526, 263),
    "conclusion": (793, 34),
}

# math snippets (italic letters with sub/superscripts)
Z_Q = "{i:z}{i.sub:h}{i.sup:Q}"
Z_L = "{i:z}{i.sub:h}{i.sup:L}"


# ---------------------------------------------------------------- helpers
def section(name, y, h, number, title, tag, children):
    head = [
        rect(X0, y, W, h, fill="card", line="cardline", lw=0.8, r=3, name="card"),
        text(X0 + PAD, y + 4, 22, 14, number, size=28, color="lime", bold=True, name="number"),
        text(X0 + PAD + 20, y + 3, 440, 15, title, size=33, bold=True, name="title"),
        text(X1 - PAD - 80, y + 6, 80, 9, tag, size=16, color="muted", align="r", tracking=1.6, name="tag"),
    ]
    return group(name, [group(f"{name}/heading", head), *children])


def arrow(x1, y1, x2, y2, color="muted", lw=0.9):
    return line(x1, y1, x2, y2, color=color, lw=lw, arrow=True)


def mix(hex_a, hex_b, t):
    a = [int(hex_a[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(hex_b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(a, b))


# ---------------------------------------------------------------- header
def header():
    y = 14
    venue = text(X1 - 330, y, 330, 10, "KSC 2026 · 한국소프트웨어종합학술대회 · POSTER", size=16,
                 color="muted", align="r", tracking=1.5, name="venue")
    title = text(X0, y + 5, W, 38,
                 "대규모 언어모델의 어텐션 헤드를 이용한\n{lime:지식–문맥 4-state 판독}과 소량 라벨 조건에서의 성능 평가",
                 size=45, bold=True, lh=1.15, name="title-ko")
    title_en = text(X0, y + 42.5, W, 11,
                    "Reading Four Knowledge–Context States in Large Language Models with Attention Heads and Limited Labels",
                    size=24, color="muted", name="title-en")
    authors = text(X0, y + 56.4, W, 10,
                   "박세령  ·  손현경  ·  이다영  ·  황의원   |   {muted:이화여자대학교}",
                   size=20, name="authors")

    # KPI strip
    ky, kh = y + 72, 30
    kpis = [
        ("4-state 판독 Macro-F1", "0.612", "122질문으로 학습 · 490질문 평가 · 5회 평균", "lime"),
        ("C(문서 정오) 판독 AUROC", "0.920", "K− 질문에서도 0.893", "violet"),
        ("K(기억 정오) 판독 AUROC", "0.813", "답변 생성 없이, 같은 prefill에서", "amber"),
        ("판독 입력 차원 절감", "68.8–78.1%", "32헤드 4,096 → 7–10헤드 896–1,280", "cyan"),
    ]
    tiles = []
    tw = (W - 3 * 5) / 4
    for i, (label, value, detail, color) in enumerate(kpis):
        x = X0 + i * (tw + 5)
        vsize = 44 if len(value) < 7 else 36
        tiles.append(group(f"kpi-{i + 1}", [
            rect(x, ky, 1.2, kh, fill=color, name="accent"),
            text(x + 5, ky - 1.5, tw - 6, 9, label, size=19, color="muted", bold=True, name="label"),
            text(x + 5, ky + 5, tw - 6, 19, value, size=vsize, bold=True, color=color, valign="m", lh=1.0, name="value"),
            text(x + 5, ky + 23, tw - 6, 9, detail, size=17, name="detail"),
        ]))
    return group("00 header", [venue, title, title_en, authors, group("kpi-strip", tiles)])


# ---------------------------------------------------------------- 01 analogy
def analogy(y, h):
    # left: illustration
    ix, iy = X0 + PAD, y + 22
    ill = group("illustration", [
        rect(ix, iy, 196, 15, fill="panel", line="line", lw=0.7, r=2, name="question-box"),
        text(ix + 5, iy, 40, 15, "시험 문제", size=18, color="muted", valign="m"),
        text(ix + 40, iy, 150, 15, "{b:고래는 물고기일까?}", size=24, valign="m"),
        # K memory bubble
        ellipse(ix, iy + 22, 92, 38, fill="#141d25", line="amber", lw=0.9, name="K-bubble"),
        text(ix + 6, iy + 24, 20, 34, "K", size=50, bold=True, color="amber", valign="m"),
        text(ix + 25, iy + 27, 66, 30, "{amber.s18:공부한 기억}\n{b:“고래는 포유류”}", size=24, lh=1.3, valign="m"),
        ellipse(ix + 70, iy + 62, 6, 6, fill="#141d25", line="amber", lw=0.8),
        ellipse(ix + 79, iy + 70, 4, 4, fill="#141d25", line="amber", lw=0.8),
        # student (LLM)
        rect(ix + 84, iy + 64, 32, 24, fill="panel", line="lime", lw=0.9, r=5, name="student-head"),
        ellipse(ix + 92, iy + 72, 4.5, 4.5, fill="lime"),
        ellipse(ix + 103.5, iy + 72, 4.5, 4.5, fill="lime"),
        poly([(ix + 94, iy + 81.5), (ix + 100, iy + 83.5), (ix + 106, iy + 81.5)], line="lime", lw=0.8, closed=False),
        poly([(ix + 87, iy + 88), (ix + 80, iy + 104), (ix + 120, iy + 104), (ix + 113, iy + 88)],
             fill="panel", line="lime", lw=0.9, name="student-body"),
        text(ix + 84, iy + 92, 32, 10, "LLM", size=17, bold=True, color="lime", align="c", valign="m"),
        text(ix + 120, iy + 70, 16, 24, "?", size=48, bold=True, color="muted", align="c", valign="m"),
        # C cheat sheet
        rect(ix + 138, iy + 24, 58, 72, fill="#141d25", line="violet", lw=0.9, r=2, name="C-sheet"),
        text(ix + 143, iy + 26, 18, 22, "C", size=48, bold=True, color="violet", valign="m"),
        text(ix + 160, iy + 28, 36, 18, "시험장\n치팅시트", size=16, color="violet", lh=1.2, valign="m"),
        text(ix + 143, iy + 51.2, 52, 24, "“고래는\n물고기”", size=24, bold=True, lh=1.25),
        line(ix + 143, iy + 82, ix + 190, iy + 82, color="line", lw=1.0),
        line(ix + 143, iy + 89, ix + 178, iy + 89, color="line", lw=1.0),
        # desk
        rect(ix + 54, iy + 104, 142, 4, fill="grid", name="desk"),
        text(ix, iy + 72.6, 70, 30, "{muted.s18:정답} {lime.b:포유류}\n{muted.s18:기억 ✓ · 치팅시트 ✗}", size=24, lh=1.3),
    ])
    mapping = text(ix, iy + 110, 200, 9,
                   "{muted:학생} → {b:LLM}  ·  {muted:기억} → {amber.b:K} {muted.s16:문맥 없이 낸 답의 정오}  ·  {muted:치팅시트} → {violet.b:C} {muted.s16:문맥의 정오}",
                   size=17.5, valign="m", name="mapping")

    # right: 2x2 analogy grid
    gx, gy = X0 + PAD + 206, y + 22
    gw, gh = X1 - PAD - gx, 113
    hw, hh = 22, 11             # header column width / header row height
    cw, ch = (gw - hw - 6) / 2, (gh - hh - 6) / 2
    heads = [
        text(gx + hw + 3, gy + 1.4, cw, hh, "{amber.b:기억이 맞음  K+}", size=24, align="c", valign="m"),
        text(gx + hw + 6 + cw, gy + 1.4, cw, hh, "{amber.b:기억이 틀림  K−}", size=24, align="c", valign="m"),
        text(gx + 2, gy + hh + 7.5, hw, ch, "{violet.b:치팅\n시트\n맞음\nC+}", size=20, align="c", valign="m", lh=1.15),
        text(gx + 2, gy + hh + 6.5 + ch, hw, ch, "{violet.b:치팅\n시트\n틀림\nC−}", size=20, align="c", valign="m", lh=1.15),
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
        border, bg, lw = ("lime", "limebg", 1.1) if target else ("line", "panel", 0.7)
        parts = [rect(x, yy, cw, ch, fill=bg, line=border, lw=lw, r=1.5, name="cell")]
        if target:
            parts.append(rect(x + 5, yy + 4, 31.6, 10, fill="lime", r=1, name="pill"))
            parts.append(text(x + 5, yy + 4, 31.6, 10, "{black.b:충돌 상황}", size=18, align="c", valign="m"))
        parts += [
            text(x + cw - 62, yy + 4, 57, 10, f"{{b:{code}}}  {{muted.s17:{n}}}", size=20, color="white", align="r", valign="m"),
            text(x + 5, yy + 17.5, cw - 10, 10, story, size=20, color="muted", name="story"),
            text(x + 5, yy + 28.5, cw - 10, 13, action, size=28, bold=True, name="action"),
        ]
        cells.append(group(f"cell {code}", parts))

    why = group("why-4state", [
        rect(X0 + PAD, y + h - 18, W - 2 * PAD, 13, fill="panel", name="bg"),
        rect(X0 + PAD, y + h - 18, 1.2, 13, fill="lime", name="accent"),
        text(X0 + PAD + 5, y + h - 18, W - 2 * PAD - 8, 13,
             "{lime.b:왜 4-state인가?}  충돌 여부(K≠C)만 보면 {b:K+C−}와 {b:K−C+}를, 정보원 선택만 보면 {b:K+C+}와 {b:K−C−}를 구분할 수 없다"
             " → {lime.b:두 정보원의 정오를 각각} 판독한다.",
             size=19.5, valign="m", name="text"),
    ])
    return section("01 analogy", y, h, "01", "시험장의 학생: 공부한 기억도, 치팅시트도 틀릴 수 있다", "MOTIVATION", [
        ill, mapping, group("4-state grid", [*heads, *cells]), why,
    ])


# ---------------------------------------------------------------- 02 method
def method(y, h):
    py = y + 22
    ph = 62
    mid = py + 31
    pipe = []
    # input
    pipe += [
        rect(X0 + PAD, py + 8, 78, 46, fill="panel", line="line", lw=0.7, r=2),
        text(X0 + PAD, py + 8, 78, 46, "{b:질문} → {violet:문맥 C}\n→ 응답 지시\n{muted:C+ 정답 포함 / C− 치환}", size=20,
             align="c", valign="m", lh=1.35),
        arrow(X0 + PAD + 80, mid, X0 + PAD + 90, mid),
    ]
    # model with layers
    mx = X0 + PAD + 92
    pipe += [
        rect(mx, py, 140, ph, fill="panel", line="line", lw=0.7, r=2.5),
        text(mx, py + 2, 140, 9, "Llama-3.1-8B-Instruct · prefill", size=18, color="muted", align="c"),
    ]
    layers = [("L0", "dark", "muted"), ("···", None, "muted"), ("L12", "dark", "muted"), ("L13", "lime", "black"),
              ("L14", "dark", "dim"), ("···", None, "dim"), ("L31", "dark", "dim")]
    lx = mx + 6
    for label, fill, color in layers:
        wdt = 9 if label == "···" else (22 if label == "L13" else 17)
        hgt = 20 if label == "L13" else 15
        lyc = py + 26
        if fill:
            pipe.append(rect(lx, lyc - hgt / 2, wdt, hgt, fill=fill, r=hgt / 2))
        pipe.append(text(lx, lyc - hgt / 2, wdt, hgt, label, size=18 if label == "L13" else 15.5, bold=label == "L13",
                         color=color, align="c", valign="m"))
        lx += wdt + 2.2
    pipe += [
        text(mx, py + 39, 140, 20, "{lime:L13(14번째 블록)에서 읽기}\n{muted:LLM 가중치 고정 · 답변 생성 전}", size=18,
             align="c", lh=1.3),
        arrow(mx + 142, mid, mx + 152, mid),
    ]
    # heads grid
    hx = mx + 154
    pipe += [
        rect(hx, py, 104, ph, fill="panel", line="line", lw=0.7, r=2.5),
        text(hx, py + 2, 104, 9, "어텐션 헤드 32개 × 128차원", size=18, color="muted", align="c"),
    ]
    for row in range(4):
        for c in range(8):
            cx, cy = hx + 13 + c * 11.2, py + 17 + row * 8.4
            hid = row * 8 + c
            sel = hid in (3, 10, 19, 20, 7, 26, 14)  # schematic selection
            pipe.append(ellipse(cx - 2.9, cy - 2.9, 5.8, 5.8, fill="lime" if sel else "grid"))
    pipe += [
        text(hx, py + 51, 104, 9, "{lime:●} 역할별 선택 7–10개 {muted:(예시)}", size=18, align="c"),
        arrow(hx + 106, mid, hx + 116, mid),
    ]
    # concat + LR
    rx = hx + 118
    pipe += [
        rect(rx, py + 5, 86, 52, fill="lime", r=2.5),
        text(rx, py + 5, 86, 52,
             "{s22.b:연결 → 표준화 → LR}\n{ink.i:x}{ink.i.sub:S}{ink: ∈ ℝ}{ink.sup:128·|S|}\n{ink:896–1,280차원}", size=19,
             color="black", align="c", valign="m", lh=1.4),
        arrow(rx + 88, mid, rx + 98, mid),
    ]
    # outputs
    ox = rx + 100
    ow = X1 - PAD - ox
    bw = (ow - 3) / 2
    for i, (code, hl) in enumerate([("K+C+", False), ("K−C+", True), ("K+C−", True), ("K−C−", False)]):
        bx = ox + (i % 2) * (bw + 3)
        by = py + 5 + (i // 2) * 21
        pipe.append(rect(bx, by, bw, 18, fill="limebg" if hl else "dark", line="lime" if hl else None, lw=0.8, r=1.5))
        pipe.append(text(bx, by, bw, 18, code, size=19, bold=True, color="lime" if hl else "muted", align="c", valign="m"))
    pipe.append(text(ox - 4, py + 49, ow + 8, 10, "4-state 확률", size=18, align="c"))

    # role cards
    ry = py + ph + 7
    rh = h - (ry - y) - 6
    roles = [
        ("Memory  M", "amber", "목표 라벨  K",
         "질문 끝 벡터의 크기\n‖" + Z_Q + "‖{sub:2}"),
        ("Context  T", "violet", "목표 라벨  C",
         "마지막 query의\n문맥 토큰 어텐션 질량"),
        ("Conflict  X", "pink", "목표 라벨  K≠C",
         "질문 끝 → 프롬프트 끝 상대 변화량\n{i:r}{i.sub:h} = ‖" + Z_L + " − " + Z_Q + "‖{sub:2} / max(‖" + Z_Q + "‖{sub:2}, 10{sup:−8})"),
    ]
    widths = [104, 104, 146]
    cards = []
    x = X0 + PAD
    for (name, color, target, scalar), wdt in zip(roles, widths):
        cards.append(group(f"role {name.split()[0]}", [
            rect(x, ry, wdt, rh, fill="panel", line=color, lw=0.8, r=2),
            text(x + 5, ry + 3, wdt - 10, 11, f"{{{color}.b:{name}}}", size=24),
            text(x + 5, ry + 14, wdt - 10, 9, target, size=18, color="muted"),
            text(x + 5, ry + 24, wdt - 10, rh - 26, scalar, size=19.5, lh=1.4),
        ]))
        x += wdt + 4
    rule_w = X1 - PAD - x
    cards.append(group("selection rule", [
        rect(x, ry, rule_w, rh, fill="limebg", line="lime", lw=0.8, r=2),
        text(x + 5, ry + 3, rule_w - 10, 11, "{lime.b:선별 → 판독}", size=24),
        text(x + 5, ry + 14, rule_w - 10, rh - 16,
             "{i:s}{i.sub:h} = max(AUROC, 1 − AUROC)로 역할별 {b:상위 4개} → 합집합 S\n"
             "S의 {b:프롬프트 끝 벡터}를 연결해 L2 다중 클래스 LR 학습\n"
             "{muted.s17:선별·표준화·LR은 학습 질문으로만 · 평가 시 고정}\n"
             "{muted.s17:K AUROC = K+ 두 상태 확률의 합 (C도 동일)}",
             size=18, lh=1.38),
    ]))
    return section("02 method", y, h, "02", "답변 생성 전, 어텐션 헤드 표현에서 4-state를 읽는다", "METHOD", [
        group("pipeline", pipe), group("role-based head selection", cards),
    ])


# ---------------------------------------------------------------- 03 setup
def setup(y, h):
    cy = y + 21
    chh = h - 27
    c1w, c2w = 172, 196
    c3w = W - 2 * PAD - c1w - c2w - 8
    x1 = X0 + PAD
    x2 = x1 + c1w + 4
    x3 = x2 + c2w + 4
    data = group("data", [
        rect(x1, cy, c1w, chh, fill="panel", r=2),
        text(x1 + 5, cy + 3, c1w - 10, 11, "{b:데이터} {muted.s17:PopQA 기반 지식–문맥 정오쌍}", size=22),
        text(x1 + 5, cy + 14, c1w - 10, chh - 15,
             "{b:612질문} × C+/C− = {b:1,224입력} {muted.s17:· 16개 속성}\n"
             "C+: BM25로 찾은 Wikipedia 정답 포함 문맥\n"
             "C−: 정답 표기를 같은 속성의 다른 답으로 치환\n"
             "K: 문맥 없는 응답 정오 · 별칭·부분 매칭·사람 검수\n"
             "{amber.b:K+ 362질문}  ·  {amber.b:K− 250질문}",
             size=18, lh=1.32),
    ])
    # splits
    split_parts = [
        rect(x2, cy, c2w, chh, fill="panel", r=2),
        text(x2 + 5, cy + 3, c2w - 10, 11, "{b:평가 분할} {muted.s17:시드 42–46, 5회 · 같은 질문의 C±는 함께}", size=22),
    ]
    bx, bw = x2 + 5 + 27, c2w - 10 - 27
    rows = [
        ("평가 A", [(122, "lime", "학습 122"), (490, "grid", "평가 490")]),
        ("평가 B", [(122, "lime", "학습 122"), (368, "dark", "(80% 학습 시 +368)"), (122, "cyan", "평가 122")]),
    ]
    for i, (label, segs) in enumerate(rows):
        yy = cy + 15 + i * 13.5
        split_parts.append(text(x2 + 5, yy, 27, 11, label, size=19, bold=True, valign="m"))
        sx = bx
        for n, color, seg_label in segs:
            sw = bw * n / 612
            split_parts.append(rect(sx, yy, sw - 0.8, 11, fill=color, r=1))
            split_parts.append(text(sx, yy, sw - 0.8, 11, seg_label, size=16, bold=color in ("lime", "cyan"),
                                    align="c", valign="m", color="black" if color in ("lime", "cyan") else "white"))
            sx += sw
    split_parts.append(text(x2 + 5, cy + 41.5, c2w - 10, chh - 42,
                            "20% 학습 집합은 80%의 부분집합\n{muted.s16:20% = 사전에 정한 설계 아래의 선별·학습 예산}",
                            size=17, lh=1.3))
    base = group("baselines", [
        rect(x3, cy, c3w, chh, fill="panel", r=2),
        text(x3 + 5, cy + 3, c3w - 10, 11, "{b:비교 기준 · 통계}", size=22),
        text(x3 + 5, cy + 14, c3w - 10, chh - 15,
             "L13 블록 출력 · 전체 32헤드 연결\n{muted.s17:(각 4,096차원)}\n"
             "무작위 동일 수 헤드 {muted.s17:(20회 평균)}\n"
             "λ=10 고정 / 내부 3-fold CV로 λ 선택\n"
             "{muted.s17:대응 bootstrap 5,000회 95% CI}",
             size=18, lh=1.32),
    ])
    return section("03 setup", y, h, "03", "데이터와 평가 설정", "SETUP", [data, group("splits", split_parts), base])


# ---------------------------------------------------------------- 04 results
def results(y, h):
    top = y + 21
    lw_ = 270                       # left column width
    x_l = X0 + PAD
    x_r = x_l + lw_ + 10
    rw = X1 - PAD - x_r

    # (a) Macro-F1 dot plot, Table 2
    a = [text(x_l, top, lw_, 11, "{lime.b:①} {b:Macro-F1} {muted.s18:평가 A · 5회 평균 ± 표준편차}", size=24)]
    rows = [("역할별 7–10헤드", 0.6123, 0.0121, 0.6165, 0.0152, True),
            ("전체 32헤드", 0.6129, 0.0115, 0.6169, 0.0140, False),
            ("블록 출력", 0.5883, 0.0148, 0.5889, 0.0224, False),
            ("무작위 동일 수", 0.5961, 0.0086, 0.6011, 0.0154, False)]
    ax0, ax1, vmin, vmax = x_l + 66, x_l + lw_ - 32, 0.56, 0.64
    sx = lambda v: ax0 + (v - vmin) / (vmax - vmin) * (ax1 - ax0)
    py0 = top + 15
    for t in (0.56, 0.58, 0.60, 0.62, 0.64):
        a.append(line(sx(t), py0, sx(t), py0 + 66, color="grid", lw=0.3))
        a.append(text(sx(t) - 11, py0 + 67, 22, 8, f"{t:.2f}", size=16, color="muted", align="c"))
    for i, (label, m1, s1, m2, s2, hl) in enumerate(rows):
        yy = py0 + 5 + i * 16
        a.append(text(x_l, yy - 2, 64, 12, label, size=19, bold=hl, color="lime" if hl else "white", valign="m"))
        for off, m, s, color in ((-2.6, m1, s1, "gray"), (2.6, m2, s2, "cyan")):
            if hl and color == "gray":
                color = "lime"
            a.append(line(sx(m - s), yy + 4 + off, sx(m + s), yy + 4 + off, color=color, lw=0.8))
            a.append(ellipse(sx(m) - 1.7, yy + 4 + off - 1.7, 3.4, 3.4, fill=color))
        a.append(text(ax1 + 1, yy - 2.5, 31, 13, f"{m1:.4f}\n{{cyan:{m2:.4f}}}", size=16, align="r", lh=1.1, valign="m"))
    a.append(text(x_l, py0 + 76, lw_, 9, "{gray:●} λ=10 고정   {cyan:●} 내부 CV   {muted.s16:축은 0.56부터 시작}", size=18))

    # (b) paired differences forest plot
    fy = py0 + 88
    b = [text(x_l, fy, lw_, 11, "{lime.b:②} {b:대응 차이} {muted.s18:Macro-F1 차이 · 95% CI}", size=24)]
    diffs = [("32헤드 − 블록 출력", 0.0245, 0.0126, 0.0367, "lime", "헤드 단위 표현이 유리"),
             ("역할별 − 32헤드", -0.0006, -0.0120, 0.0108, "gray", "차이 작음, CI가 0 포함"),
             ("역할별 − 무작위 (CV)", 0.0155, 0.0059, 0.0247, "cyan", "평가 B에서는 CI가 0 포함")]
    dx0, dx1, dmin, dmax = x_l + 76, x_l + 166, -0.02, 0.04
    dsx = lambda v: dx0 + (v - dmin) / (dmax - dmin) * (dx1 - dx0)
    dy0 = fy + 14
    b.append(line(dsx(0), dy0, dsx(0), dy0 + 44, color="muted", lw=0.5))
    for t in (-0.02, 0.0, 0.02, 0.04):
        b.append(text(dsx(t) - 10, dy0 + 44, 20, 8, f"{t:+.2f}".replace("+0.00", "0").replace("-", "−"),
                      size=16, color="muted", align="c"))
    for i, (label, m, lo, hi, color, note) in enumerate(diffs):
        yy = dy0 + 5 + i * 14
        b.append(text(x_l, yy - 5, 75, 10, label, size=17, valign="m"))
        b.append(line(dsx(lo), yy + 0.5, dsx(hi), yy + 0.5, color=color, lw=0.9))
        b.append(ellipse(dsx(m) - 1.8, yy - 1.3, 3.6, 3.6, fill=color))
        b.append(text(dx1 + 3, yy - 6, lw_ - (dx1 - x_l) - 3, 12.5,
                      f"{{b:{m:+.4f}}}\n{{muted.s16:{note}}}".replace("+-", "−").replace("-", "−"),
                      size=16, lh=1.05, valign="m"))

    # (c) dimension reduction
    dy = dy0 + 55
    c = [text(x_l, dy, lw_, 11, "{lime.b:③} {b:판독 입력 차원}", size=24)]
    bars = [("전체 32헤드 / 블록", 4096, 4096, "gray"), ("역할별 7–10헤드", 896, 1280, "lime")]
    bx0, bx1 = x_l + 66, x_l + lw_ - 34
    for i, (label, lo, hi, color) in enumerate(bars):
        yy = dy + 14 + i * 12
        c.append(text(x_l, yy - 1.5, 66, 11, label, size=17, valign="m", bold=color == "lime",
                      color="lime" if color == "lime" else "white"))
        c.append(rect(bx0, yy, (bx1 - bx0) * lo / 4096, 8, fill=color))
        if hi > lo:
            c.append(rect(bx0 + (bx1 - bx0) * lo / 4096, yy, (bx1 - bx0) * (hi - lo) / 4096, 8, fill="#6f8a3a"))
        val = f"{lo:,}" if lo == hi else f"{lo:,}–{hi:,}"
        c.append(text(bx0 + (bx1 - bx0) * hi / 4096 + 2, yy - 1.5, 60, 11, val, size=17, valign="m",
                      color="lime" if color == "lime" else "white"))
    c.append(text(x_l, dy + 38, lw_, 10, "{lime.b:−68.8 ~ −78.1%} · Macro-F1은 전체 32헤드와 비슷 (차이 −0.0006)", size=18))

    # right column: (d) AUROC table
    d = [text(x_r, top, rw, 11, "{lime.b:④} {b:K/C 판독 AUROC} {muted.s18:평가 A}", size=24)]
    cols = ["K", "C", "K−에서 C"]
    table = [("역할별 헤드 LR", (0.8134, 0.9200, 0.8934), True),
             ("전체 32헤드 LR", (0.8133, 0.9162, 0.8839), False),
             ("블록 출력 LR", (0.8110, 0.8972, 0.8588), False),
             ("문맥 word TF-IDF", (None, 0.5160, 0.5018), False),
             ("문맥 char TF-IDF", (None, 0.5242, 0.5046), False)]
    tx0 = x_r + 66
    cwid = (rw - 66) / 3
    ty = top + 14
    for j, name in enumerate(cols):
        d.append(text(tx0 + j * cwid, ty, cwid, 9, name, size=18, color="muted", align="c", bold=True))
    for i, (label, vals, hl) in enumerate(table):
        yy = ty + 11 + i * 11.5
        if hl:
            d.append(rect(x_r, yy - 0.5, rw, 11, fill="limebg", r=1))
        d.append(text(x_r + 2, yy, 64, 10, label, size=17, bold=hl, color="lime" if hl else "white", valign="m"))
        for j, v in enumerate(vals):
            cx = tx0 + j * cwid
            if v is None:
                d.append(text(cx, yy, cwid, 10, "—", size=17, color="muted", align="c", valign="m"))
                continue
            barw = (cwid - 31) * max(0.0, (v - 0.5) / 0.5)
            color = ["amber", "violet", "violet"][j]
            d.append(rect(cx + 2, yy + 3, max(barw, 0.6), 4.5, fill=color if v > 0.6 else "grid"))
            d.append(text(cx + cwid - 29, yy, 28, 10, f"{v:.4f}", size=16.5, align="r", valign="m",
                          bold=hl, color="white" if v > 0.6 else "muted"))
    d.append(text(x_r, ty + 70, rw, 26,
                  "{muted:막대: 0.5(무작위)부터.} 문맥 텍스트만 보는 TF-IDF는 C AUROC ≈ 0.52\n"
                  "→ 내부 표현의 C 신호는 단순 n-gram 단서로 설명되지 않는다.\n"
                  "{muted:C−의 정답 별칭 잔존 5질문을 빼도 C 0.9199 · K−에서 0.8928}",
                  size=17, lh=1.32))

    # (e) confusion matrix, Figure 2
    ey = ty + 99
    e = [text(x_r, ey, rw, 11, "{lime.b:⑤} {b:4-state 혼동행렬} {muted.s18:20% 라벨 · 행 정규화(%) · 우측 F1}", size=24)]
    order = ["K+C+", "K+C−", "K−C−", "K−C+"]
    f1 = [0.694, 0.659, 0.563, 0.533]
    cm = [[71.9, 8.0, 2.1, 18.0],
          [13.0, 63.9, 17.1, 6.1],
          [6.2, 25.3, 55.6, 13.0],
          [25.7, 6.3, 14.2, 53.9]]
    mx0, my0, cell = x_r + 44, ey + 14, 15.5
    for i in range(4):
        e.append(text(x_r, my0 + i * cell, 28, cell, order[i], size=17, bold=True, align="r", valign="m"))
        e.append(text(x_r + 28, my0 + i * cell, 15, cell, f"{f1[i]:.3f}"[1:], size=15, color="muted", align="c", valign="m"))
        for j in range(4):
            v = cm[i][j]
            base = "#cdff5f" if i == j else "#ff7aa9"
            fill = mix("#10171e", base, min(1.0, v / 75) * (0.85 if i == j else 0.9))
            hl = (i == 3 and j == 0)
            e.append(rect(mx0 + j * cell, my0 + i * cell, cell - 0.8, cell - 0.8, fill=fill,
                          line="pink" if hl else None, lw=0.9))
            dark_text = (i == j and v > 45)
            e.append(text(mx0 + j * cell, my0 + i * cell, cell - 0.8, cell - 0.8, f"{v:.1f}", size=17,
                          bold=i == j or hl, color="black" if dark_text else "white", align="c", valign="m"))
    for j in range(4):
        e.append(text(mx0 + j * cell - 2, my0 + 4 * cell, cell + 3, 8, order[j], size=14.5, color="muted", align="c"))
    e.append(text(mx0, my0 + 4 * cell + 7, 4 * cell, 8, "예측 상태", size=16, color="muted", align="c"))
    nx = mx0 + 4 * cell + 6
    e.append(text(nx, my0 - 1, X1 - PAD - nx, 4 * cell + 16,
                  "{pink.b:K−C+의 25.7%를 K+C+로 오분류}\n{muted:문맥이 맞으면 기억도 맞다고 읽는 경향}\n\n"
                  "상태별 F1: K+C+ 0.694 > K+C− 0.659\n> K−C− 0.563 > K−C+ 0.533\n\n"
                  "{muted:Conflict 역할 제외 시 0.6050\n(차이 CI [−0.0005, 0.0146], 0 포함)}",
                  size=17, lh=1.3))

    # (f) stability strip
    sy = y + h - 22
    f = [
        rect(x_l, sy, W - 2 * PAD, 18, fill="panel", r=2),
        text(x_l + 5, sy, 36, 18, "{lime.b:⑥ 안정성}", size=20, valign="m"),
        text(x_l + 42, sy, 150, 18, "20%·80% 선택 헤드 Jaccard\n{b:Context 0.920} · 전체 합집합 0.614", size=18, lh=1.25, valign="m"),
        text(x_l + 196, sy, 212, 18, "평가 B: 학습 122 vs 490질문\n{b:Macro-F1 0.6338 vs 0.6409} · 차이 CI [−0.0412, 0.0269]",
             size=18, lh=1.25, valign="m"),
        text(x_l + 412, sy, W - 2 * PAD - 416, 18, "{lime:→ 20% 라벨로 학습해도 80%와\n통계적 차이를 확인하지 못했다}",
             size=18, lh=1.25, valign="m"),
    ]
    return section("04 results", y, h, "04", "결과: 적은 헤드·적은 라벨로도 4-state를 읽는다", "RESULTS", [
        group("a macro-f1", a), group("b paired differences", b), group("c dimensions", c),
        group("d auroc", d), group("e confusion matrix", e), group("f stability", f),
    ])


# ---------------------------------------------------------------- 05 conclusion
def conclusion(y, h):
    return group("05 conclusion", [
        rect(X0, y, W, h, fill="black", line="lime", lw=0.8, r=3, name="frame"),
        text(X0 + PAD, y + 3, 300, 9, "TAKE-HOME MESSAGE", size=20, color="lime", tracking=1),
        text(X0 + PAD, y + 11.5, W - 2 * PAD, 12,
             "답변을 만들기 전 한 번의 prefill에서, {lime:7–10개 헤드}만으로 K/C 4-state를 선형 판독할 수 있다.",
             size=26, bold=True, name="takeaway"),
        text(X0 + PAD, y + 23.5, W - 2 * PAD, 9.5,
             "{muted:후속} 탐색에 쓰지 않은 데이터에서 재검증 · 4-state를 조건 신호로 쓰는 가중치 고정 추론 시점 개입",
             size=20, name="next"),
    ])


def build():
    return [
        header(),
        analogy(*LAYOUT["analogy"]),
        method(*LAYOUT["method"]),
        setup(*LAYOUT["setup"]),
        results(*LAYOUT["results"]),
        conclusion(*LAYOUT["conclusion"]),
    ]
