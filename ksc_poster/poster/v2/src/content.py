"""KSC 2026 poster content (A1 portrait, 594 x 841 mm).

All numbers come from the submitted KSC 2026 paper
(ksc_poster/[KSC 2026] 대규모 언어모델의 지식–문맥 4-state 판독.pdf): Tables 2–3, Figure 2 and the text.
Edit text here, then run build.py. Coordinates are in millimetres from the top-left corner.
"""
from __future__ import annotations

from engine import ellipse, group, line, poly, rect, text

TITLE = "KSC 2026 · 지식–문맥 4-state 판독 · A1 포스터"
PAGE_W, PAGE_H = 594, 841
X0, W = 14, 566            # content area
X1 = X0 + W
PAD = 6                    # inner padding of a section card


# ---------------------------------------------------------------- helpers
def section(name, y, h, number, title, tag, children):
    head = [
        rect(X0, y, W, h, fill="card", line="cardline", lw=0.8, r=3, name="card"),
        text(X0 + PAD, y + 4, 22, 14, number, size=28, color="lime", bold=True, name="number"),
        text(X0 + PAD + 20, y + 3, 440, 15, title, size=33, bold=True, name="title"),
        text(X1 - PAD - 80, y + 6, 80, 9, tag, size=15, color="muted", align="r", tracking=1.6, name="tag"),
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
    logo = group("logo", [
        poly([(X0 + 1, y + 9), (X0 + 6, y + 1.5), (X0 + 11, y + 9)], line="lime", lw=0.7, name="logo-triangle"),
        line(X0 + 3.6, y + 5.5, X0 + 8.4, y + 5.5, color="lime", lw=0.7),
        ellipse(X0 + 4.9, y + 0.4, 2.2, 2.2, fill="lime"),
        ellipse(X0 - 0.1, y + 7.9, 2.2, 2.2, fill="cyan"),
        ellipse(X0 + 9.9, y + 7.9, 2.2, 2.2, fill="lime"),
        text(X0 + 15, y - 1, 120, 12, "ALLTOLOGY", size=26, bold=True, tracking=3, name="wordmark"),
    ])
    venue = text(X1 - 330, y, 330, 10, "KSC 2026 · 한국소프트웨어종합학술대회 · POSTER", size=15,
                 color="muted", align="r", tracking=1.5, name="venue")
    title = text(X0, y + 14, W, 38,
                 "대규모 언어모델의 어텐션 헤드를 이용한\n{lime:지식–문맥 4-state 판독}과 소량 라벨 조건에서의 성능 평가",
                 size=45, bold=True, lh=1.15, name="title-ko")
    title_en = text(X0, y + 53, W, 9,
                    "Reading Four Knowledge–Context States in Large Language Models with Attention Heads and Limited Labels",
                    size=17, color="muted", name="title-en")
    authors = text(X0, y + 62, W, 10,
                   "박세령{muted.s16: ○}  ·  손현경  ·  이다영  ·  황의원          {muted:이화여자대학교}",
                   size=20, name="authors")

    # KPI strip
    ky, kh = y + 76, 30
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
        text(ix + 5, iy, 40, 15, "시험 문제", size=17, color="muted", valign="m"),
        text(ix + 40, iy, 150, 15, "{b:고래는 물고기일까?}", size=24, valign="m"),
        # K memory bubble
        ellipse(ix, iy + 22, 92, 38, fill="#141d25", line="amber", lw=0.9, name="K-bubble"),
        text(ix + 6, iy + 24, 20, 34, "K", size=50, bold=True, color="amber", valign="m"),
        text(ix + 25, iy + 27, 66, 30, "{amber.s16:공부한 기억}\n{b:“고래는 포유류”}", size=21, lh=1.35, valign="m"),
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
        text(ix + 160, iy + 28, 36, 18, "시험장\n치팅시트", size=15, color="violet", lh=1.2, valign="m"),
        text(ix + 143, iy + 50, 52, 24, "“고래는\n물고기”", size=21, bold=True, lh=1.3),
        line(ix + 143, iy + 82, ix + 190, iy + 82, color="line", lw=1.0),
        line(ix + 143, iy + 89, ix + 178, iy + 89, color="line", lw=1.0),
        # desk
        rect(ix + 54, iy + 104, 142, 4, fill="grid", name="desk"),
        text(ix, iy + 72, 70, 30, "{muted.s16:정답} {lime.b:포유류}\n{muted.s16:기억 ✓ · 치팅시트 ✗}", size=20, lh=1.4),
    ])
    mapping = text(ix, iy + 110, 196, 9,
                   "{muted:학생} → {b:LLM}  ·  {muted:기억} → {amber.b:K} {muted.s16:문맥 없이 낸 답의 정오}  ·  {muted:치팅시트} → {violet.b:C} {muted.s16:문맥의 정오}",
                   size=17, valign="m", name="mapping")

    # right: 2x2 analogy grid
    gx, gy = X0 + PAD + 206, y + 22
    gw, gh = X1 - PAD - gx, 113
    hw, hh = 22, 11             # header column width / header row height
    cw, ch = (gw - hw - 6) / 2, (gh - hh - 6) / 2
    heads = [
        text(gx + hw + 3, gy, cw, hh, "{amber.b:기억이 맞음  K+}", size=19, align="c", valign="m"),
        text(gx + hw + 6 + cw, gy, cw, hh, "{amber.b:기억이 틀림  K−}", size=19, align="c", valign="m"),
        text(gx, gy + hh + 3, hw, ch, "{violet.b:치팅\n시트\n맞음\nC+}", size=17, align="c", valign="m", lh=1.15),
        text(gx, gy + hh + 6 + ch, hw, ch, "{violet.b:치팅\n시트\n틀림\nC−}", size=17, align="c", valign="m", lh=1.15),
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
            parts.append(rect(x + 5, yy + 5, 27, 8, fill="lime", r=1, name="pill"))
            parts.append(text(x + 5, yy + 5, 27, 8, "{black.b:충돌 상황}", size=15, align="c", valign="m"))
        parts += [
            text(x + cw - 60, yy + 4, 55, 10, f"{{b:{code}}}  {{muted.s16:{n}}}", size=19, color="white", align="r", valign="m"),
            text(x + 5, yy + 18, cw - 10, 10, story, size=19, color="muted", name="story"),
            text(x + 5, yy + 29, cw - 10, 13, action, size=25, bold=True, name="action"),
        ]
        cells.append(group(f"cell {code}", parts))

    why = group("why-4state", [
        rect(X0 + PAD, y + h - 18, W - 2 * PAD, 13, fill="panel", name="bg"),
        rect(X0 + PAD, y + h - 18, 1.2, 13, fill="lime", name="accent"),
        text(X0 + PAD + 5, y + h - 18, W - 2 * PAD - 8, 13,
             "{lime.b:왜 4-state인가?}  충돌 여부(K≠C)만 보면 {b:K+C−}와 {b:K−C+}를, 정보원 선택만 보면 {b:K+C+}와 {b:K−C−}를 구분할 수 없다"
             " → {lime.b:두 정보원의 정오를 각각} 판독한다.",
             size=19, valign="m", name="text"),
    ])
    return section("01 analogy", y, h, "01", "시험장의 학생: 공부한 기억도, 치팅시트도 틀릴 수 있다", "MOTIVATION", [
        ill, mapping, group("4-state grid", [*heads, *cells]), why,
    ])


# ---------------------------------------------------------------- 02 method
def method(y, h):
    py = y + 22
    ph = 58
    pipe = []
    # input
    pipe += [
        rect(X0 + PAD, py + 9, 78, 40, fill="panel", line="line", lw=0.7, r=2),
        text(X0 + PAD, py + 9, 78, 40, "{b:질문} → {violet:문맥 C}\n→ 응답 지시\n{muted.s16:C+ 정답 포함 / C− 치환}", size=18,
             align="c", valign="m", lh=1.35),
        arrow(X0 + PAD + 80, py + 29, X0 + PAD + 90, py + 29),
    ]
    # model with layers
    mx = X0 + PAD + 92
    pipe += [
        rect(mx, py, 140, ph, fill="panel", line="line", lw=0.7, r=2.5),
        text(mx, py + 2, 140, 9, "Llama-3.1-8B-Instruct · prefill", size=16, color="muted", align="c"),
    ]
    layers = [("L0", "dark", "muted"), ("···", None, "muted"), ("L12", "dark", "muted"), ("L13", "lime", "black"),
              ("L14", "dark", "dim"), ("···", None, "dim"), ("L31", "dark", "dim")]
    lx = mx + 6
    for label, fill, color in layers:
        wdt = 9 if label == "···" else (22 if label == "L13" else 17)
        hgt = 20 if label == "L13" else 15
        if fill:
            pipe.append(rect(lx, py + 29 - hgt / 2, wdt, hgt, fill=fill, r=hgt / 2))
        pipe.append(text(lx, py + 29 - hgt / 2, wdt, hgt, label, size=17 if label == "L13" else 14, bold=label == "L13",
                         color=color, align="c", valign="m"))
        lx += wdt + 2.2
    pipe += [
        text(mx, py + 41, 140, 16, "{lime:L13(14번째 블록)에서 읽기}\n{muted.s16:LLM 가중치 고정 · 답변 생성 전}", size=16,
             align="c", lh=1.3),
        arrow(mx + 142, py + 29, mx + 152, py + 29),
    ]
    # heads grid
    hx = mx + 154
    pipe += [
        rect(hx, py, 104, ph, fill="panel", line="line", lw=0.7, r=2.5),
        text(hx, py + 2, 104, 9, "어텐션 헤드 32개 × 128차원", size=16, color="muted", align="c"),
    ]
    for row in range(4):
        for c in range(8):
            cx, cy = hx + 13 + c * 11.2, py + 16 + row * 8
            hid = row * 8 + c
            sel = hid in (3, 10, 19, 20, 7, 26, 14)  # schematic selection
            pipe.append(ellipse(cx - 2.8, cy - 2.8, 5.6, 5.6, fill="lime" if sel else "grid"))
    pipe += [
        text(hx, py + 47, 104, 9, "{lime:●} 역할별 선택 7–10개 {muted.s16:(예시)}", size=15, align="c"),
        arrow(hx + 106, py + 29, hx + 116, py + 29),
    ]
    # concat + LR
    rx = hx + 118
    pipe += [
        rect(rx, py + 5, 86, 48, fill="lime", r=2.5),
        text(rx, py + 5, 86, 48, "{s20.b:연결 → 표준화 → LR}\n{ink.s16:x_S ∈ ℝ^(128·|S|)}\n{ink.s16:896–1,280차원}", size=18,
             color="black", align="c", valign="m", lh=1.4),
        arrow(rx + 88, py + 29, rx + 98, py + 29),
    ]
    # outputs
    ox = rx + 100
    ow = X1 - PAD - ox
    bw = (ow - 3) / 2
    for i, (code, hl) in enumerate([("K+C+", False), ("K−C+", True), ("K+C−", True), ("K−C−", False)]):
        bx = ox + (i % 2) * (bw + 3)
        by = py + 6 + (i // 2) * 19
        pipe.append(rect(bx, by, bw, 16, fill="limebg" if hl else "dark", line="lime" if hl else None, lw=0.8, r=1.5))
        pipe.append(text(bx, by, bw, 16, code, size=17, bold=True, color="lime" if hl else "muted", align="c", valign="m"))
    pipe.append(text(ox - 4, py + 45, ow + 8, 9, "4-state 확률", size=16, align="c"))

    # role cards
    ry = py + ph + 7
    rh = h - (ry - y) - 6
    roles = [
        ("Memory  M", "amber", "목표 라벨  K",
         "질문 끝 벡터의 크기\n{muted:‖z_h^Q‖₂}"),
        ("Context  T", "violet", "목표 라벨  C",
         "마지막 query의\n문맥 토큰 어텐션 질량"),
        ("Conflict  X", "pink", "목표 라벨  K≠C",
         "질문 끝 → 프롬프트 끝 상대 변화량\n{muted:r_h = ‖z_h^L − z_h^Q‖₂ / max(‖z_h^Q‖₂, 10⁻⁸)}"),
    ]
    widths = [112, 112, 150]
    cards = []
    x = X0 + PAD
    for (name, color, target, scalar), wdt in zip(roles, widths):
        cards.append(group(f"role {name.split()[0]}", [
            rect(x, ry, wdt, rh, fill="panel", line=color, lw=0.8, r=2),
            text(x + 5, ry + 3, wdt - 10, 10, f"{{{color}.b:{name}}}", size=22),
            text(x + 5, ry + 13, wdt - 10, 8, target, size=16, color="muted"),
            text(x + 5, ry + 22, wdt - 10, rh - 24, scalar, size=17, lh=1.35),
        ]))
        x += wdt + 4
    rule_w = X1 - PAD - x
    cards.append(group("selection rule", [
        rect(x, ry, rule_w, rh, fill="limebg", line="lime", lw=0.8, r=2),
        text(x + 5, ry + 3, rule_w - 10, 10, "{lime.b:선별 → 판독}", size=22),
        text(x + 5, ry + 13, rule_w - 10, rh - 15,
             "s_h = max(AUROC, 1 − AUROC)로 역할별 {b:상위 4개} → 합집합 S\n"
             "S의 {b:프롬프트 끝 벡터}를 연결해 L2 다중 클래스 LR 학습\n"
             "{muted.s16:선별·표준화·LR은 학습 질문으로만 · 평가 시 고정}\n"
             "{muted.s16:K AUROC = K+ 두 상태 확률의 합 (C도 동일)}",
             size=16.5, lh=1.32),
    ]))
    return section("02 method", y, h, "02", "답변 생성 전, 어텐션 헤드 표현에서 4-state를 읽는다", "METHOD", [
        group("pipeline", pipe), group("role-based head selection", cards),
    ])


# ---------------------------------------------------------------- 03 setup
def setup(y, h):
    cy = y + 21
    chh = h - 27
    c1w, c2w = 168, 200
    c3w = W - 2 * PAD - c1w - c2w - 8
    x1 = X0 + PAD
    x2 = x1 + c1w + 4
    x3 = x2 + c2w + 4
    data = group("data", [
        rect(x1, cy, c1w, chh, fill="panel", r=2),
        text(x1 + 5, cy + 3, c1w - 10, 10, "{b:데이터} {muted.s16:PopQA 기반 지식–문맥 정오쌍}", size=21),
        text(x1 + 5, cy + 13, c1w - 10, chh - 13,
             "{b:612질문} × C+/C− = {b:1,224입력} {muted.s16:· 16개 속성}\n"
             "C+: BM25로 찾은 Wikipedia 정답 포함 문맥\n"
             "C−: 정답 표기를 같은 속성의 다른 답으로 치환\n"
             "K: 문맥 없는 응답 정오 · 별칭·부분 매칭·사람 검수\n"
             "{amber:K+ 362질문}  ·  {amber:K− 250질문}",
             size=16, lh=1.32),
    ])
    # splits
    split_parts = [
        rect(x2, cy, c2w, chh, fill="panel", r=2),
        text(x2 + 5, cy + 3, c2w - 10, 10, "{b:평가 분할} {muted.s16:시드 42–46, 5회 · 같은 질문의 C±는 함께}", size=21),
    ]
    bx, bw = x2 + 5 + 26, c2w - 10 - 26
    rows = [
        ("평가 A", [(122, "lime", "학습 122"), (490, "grid", "평가 490")]),
        ("평가 B", [(122, "lime", "학습 122"), (368, "dark", "(80% 학습 시 +368)"), (122, "cyan", "평가 122")]),
    ]
    for i, (label, segs) in enumerate(rows):
        yy = cy + 17 + i * 15
        split_parts.append(text(x2 + 5, yy, 26, 10, label, size=17, bold=True, valign="m"))
        sx = bx
        for n, color, seg_label in segs:
            sw = bw * n / 612
            split_parts.append(rect(sx, yy, sw - 0.8, 10, fill=color, r=1))
            split_parts.append(text(sx, yy, sw - 0.8, 10, seg_label, size=14, align="c", valign="m",
                                    color="black" if color in ("lime", "cyan") else "white"))
            sx += sw
    split_parts.append(text(x2 + 5, cy + 43, c2w - 10, 8,
                            "20% 학습 집합은 80%의 부분집합 {muted.s16:· 사전에 정한 설계 아래의 선별·학습 예산}",
                            size=15))
    base = group("baselines", [
        rect(x3, cy, c3w, chh, fill="panel", r=2),
        text(x3 + 5, cy + 3, c3w - 10, 10, "{b:비교 기준 · 통계}", size=21),
        text(x3 + 5, cy + 14, c3w - 10, chh - 16,
             "L13 블록 출력 · 전체 32헤드 연결 {muted.s16:(각 4,096차원)}\n"
             "무작위 동일 수 헤드 {muted.s16:(반복당 20회 평균)}\n"
             "λ=10 고정 / 내부 3-fold CV로 λ 선택\n"
             "{muted.s16:대응 bootstrap 5,000회 95% CI}",
             size=17, lh=1.42),
    ])
    return section("03 setup", y, h, "03", "데이터와 평가 설정", "SETUP", [data, group("splits", split_parts), base])


# ---------------------------------------------------------------- 04 results
def results(y, h):
    parts = []
    top = y + 21
    lw_ = 270                       # left column width
    x_l = X0 + PAD
    x_r = x_l + lw_ + 10
    rw = X1 - PAD - x_r

    # (a) Macro-F1 dot plot, Table 2
    a = [text(x_l, top, lw_, 11, "{lime.b:①} {b:Macro-F1} {muted.s16:평가 A · 5회 평균 ± 표준편차}", size=23)]
    rows = [("역할별 7–10헤드", 0.6123, 0.0121, 0.6165, 0.0152, True),
            ("전체 32헤드", 0.6129, 0.0115, 0.6169, 0.0140, False),
            ("블록 출력", 0.5883, 0.0148, 0.5889, 0.0224, False),
            ("무작위 동일 수", 0.5961, 0.0086, 0.6011, 0.0154, False)]
    ax0, ax1, vmin, vmax = x_l + 62, x_l + lw_ - 30, 0.56, 0.64
    sx = lambda v: ax0 + (v - vmin) / (vmax - vmin) * (ax1 - ax0)
    py0 = top + 15
    for t in (0.56, 0.58, 0.60, 0.62, 0.64):
        a.append(line(sx(t), py0, sx(t), py0 + 66, color="grid", lw=0.3))
        a.append(text(sx(t) - 10, py0 + 67, 20, 7, f"{t:.2f}", size=15, color="muted", align="c"))
    for i, (label, m1, s1, m2, s2, hl) in enumerate(rows):
        yy = py0 + 5 + i * 16
        a.append(text(x_l, yy - 2, 60, 12, label, size=17, bold=hl, color="lime" if hl else "white", valign="m"))
        for off, m, s, color in ((-2.6, m1, s1, "gray"), (2.6, m2, s2, "cyan")):
            if hl and color == "gray":
                color = "lime"
            a.append(line(sx(m - s), yy + 4 + off, sx(m + s), yy + 4 + off, color=color, lw=0.7))
            a.append(ellipse(sx(m) - 1.6, yy + 4 + off - 1.6, 3.2, 3.2, fill=color))
        a.append(text(ax1 + 2, yy - 2, 30, 12, f"{m1:.4f}\n{{cyan:{m2:.4f}}}", size=15, align="r", lh=1.15, valign="m"))
    a.append(text(x_l, py0 + 75, lw_, 8, "{gray:●} λ=10 고정   {cyan:●} 내부 CV   {muted.s16:축은 0.56부터 시작}", size=15))

    # (b) paired differences forest plot
    fy = py0 + 86
    b = [text(x_l, fy, lw_, 11, "{lime.b:②} {b:대응 차이} {muted.s16:Macro-F1 차이 · 95% CI}", size=23)]
    diffs = [("32헤드 − 블록 출력", 0.0245, 0.0126, 0.0367, "lime", "헤드 단위 표현이 유리"),
             ("역할별 − 32헤드", -0.0006, -0.0120, 0.0108, "gray", "차이 작음, CI가 0 포함"),
             ("역할별 − 무작위 (CV)", 0.0155, 0.0059, 0.0247, "cyan", "평가 B에서는 CI가 0 포함")]
    dx0, dx1, dmin, dmax = x_l + 70, x_l + 180, -0.02, 0.04
    dsx = lambda v: dx0 + (v - dmin) / (dmax - dmin) * (dx1 - dx0)
    dy0 = fy + 14
    b.append(line(dsx(0), dy0, dsx(0), dy0 + 42, color="muted", lw=0.5))
    for t in (-0.02, 0.0, 0.02, 0.04):
        b.append(text(dsx(t) - 9, dy0 + 42, 18, 7, f"{t:+.2f}".replace("+0.00", "0"), size=15, color="muted", align="c"))
    for i, (label, m, lo, hi, color, note) in enumerate(diffs):
        yy = dy0 + 4 + i * 13
        b.append(text(x_l, yy - 4, 68, 9, label, size=15, valign="m"))
        b.append(line(dsx(lo), yy + 0.5, dsx(hi), yy + 0.5, color=color, lw=0.8))
        b.append(ellipse(dsx(m) - 1.7, yy - 1.2, 3.4, 3.4, fill=color))
        b.append(text(dx1 + 3, yy - 4, lw_ - (dx1 - x_l) - 3, 9,
                      f"{m:+.4f}  {{muted.s16:{note}}}".replace("+-", "−").replace("-", "−"), size=14, valign="m"))

    # (c) dimension reduction
    dy = dy0 + 52
    c = [text(x_l, dy, lw_, 11, "{lime.b:③} {b:판독 입력 차원}", size=23)]
    bars = [("전체 32헤드 / 블록", 4096, 4096, "gray"), ("역할별 7–10헤드", 896, 1280, "lime")]
    bx0, bx1 = x_l + 62, x_l + lw_ - 34
    for i, (label, lo, hi, color) in enumerate(bars):
        yy = dy + 14 + i * 12
        c.append(text(x_l, yy - 1, 60, 10, label, size=15, valign="m", color="lime" if color == "lime" else "white"))
        c.append(rect(bx0, yy, (bx1 - bx0) * lo / 4096, 8, fill=color))
        if hi > lo:
            c.append(rect(bx0 + (bx1 - bx0) * lo / 4096, yy, (bx1 - bx0) * (hi - lo) / 4096, 8, fill="#6f8a3a"))
        val = f"{lo:,}" if lo == hi else f"{lo:,}–{hi:,}"
        c.append(text(bx0 + (bx1 - bx0) * hi / 4096 + 2, yy - 1, 60, 10, val, size=15, valign="m",
                      color="lime" if color == "lime" else "white"))
    c.append(text(x_l, dy + 38, lw_, 9, "{lime.b:−68.8 ~ −78.1%} · Macro-F1은 전체 32헤드와 비슷 (차이 −0.0006)", size=16))

    # right column: (d) AUROC table, (e) confusion matrix
    d = [text(x_r, top, rw, 11, "{lime.b:④} {b:K/C 판독 AUROC} {muted.s16:평가 A}", size=23)]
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
        d.append(text(tx0 + j * cwid, ty, cwid, 8, name, size=16, color="muted", align="c", bold=True))
    for i, (label, vals, hl) in enumerate(table):
        yy = ty + 10 + i * 10.5
        if hl:
            d.append(rect(x_r, yy - 0.5, rw, 10, fill="limebg", r=1))
        d.append(text(x_r + 2, yy, 64, 9, label, size=15, bold=hl, color="lime" if hl else "white", valign="m"))
        for j, v in enumerate(vals):
            cx = tx0 + j * cwid
            if v is None:
                d.append(text(cx, yy, cwid, 9, "—", size=15, color="muted", align="c", valign="m"))
                continue
            barw = (cwid - 30) * max(0.0, (v - 0.5) / 0.5)
            color = ["amber", "violet", "violet"][j]
            d.append(rect(cx + 2, yy + 2.5, max(barw, 0.6), 4, fill=color if v > 0.6 else "grid"))
            d.append(text(cx + cwid - 27, yy, 26, 9, f"{v:.4f}", size=14, align="r", valign="m",
                          bold=hl, color="white" if v > 0.6 else "muted"))
    d.append(text(x_r, ty + 63, rw, 23,
                  "{muted:막대: 0.5(무작위)부터.} 문맥 텍스트만 보는 TF-IDF는 C AUROC ≈ 0.52 →\n"
                  "내부 표현의 C 신호는 단순 n-gram 단서로 설명되지 않는다.\n"
                  "{muted.s16:C−의 정답 별칭 잔존 5질문을 빼도 C 0.9199 · K−에서 0.8928}",
                  size=15, lh=1.38))

    # (e) confusion matrix, Figure 2
    ey = ty + 86
    e = [text(x_r, ey, rw, 11, "{lime.b:⑤} {b:4-state 혼동행렬} {muted.s16:20% 라벨 · 행 정규화(%) · 우측 F1}", size=23)]
    order = ["K+C+", "K+C−", "K−C−", "K−C+"]
    f1 = [0.694, 0.659, 0.563, 0.533]
    cm = [[71.9, 8.0, 2.1, 18.0],
          [13.0, 63.9, 17.1, 6.1],
          [6.2, 25.3, 55.6, 13.0],
          [25.7, 6.3, 14.2, 53.9]]
    mx0, my0, cell = x_r + 40, ey + 15, 15.5
    for i in range(4):
        e.append(text(x_r, my0 + i * cell, 26, cell, order[i], size=15, bold=True, align="r", valign="m"))
        e.append(text(x_r + 26, my0 + i * cell, 13, cell, f"{f1[i]:.3f}"[1:], size=15, color="muted", align="c", valign="m"))
        for j in range(4):
            v = cm[i][j]
            base = "#cdff5f" if i == j else "#ff7aa9"
            fill = mix("#10171e", base, min(1.0, v / 75) * (0.85 if i == j else 0.9))
            hl = (i == 3 and j == 0)
            e.append(rect(mx0 + j * cell, my0 + i * cell, cell - 0.8, cell - 0.8, fill=fill,
                          line="pink" if hl else None, lw=0.9))
            dark_text = (i == j and v > 45)
            e.append(text(mx0 + j * cell, my0 + i * cell, cell - 0.8, cell - 0.8, f"{v:.1f}", size=15,
                          bold=i == j or hl, color="black" if dark_text else "white", align="c", valign="m"))
    for j in range(4):
        e.append(text(mx0 + j * cell - 2, my0 + 4 * cell, cell + 3, 7, order[j], size=14, color="muted", align="c"))
    e.append(text(mx0, my0 + 4 * cell + 6, 4 * cell, 7, "예측 상태", size=15, color="muted", align="c"))
    nx = mx0 + 4 * cell + 6
    e.append(text(nx, my0, X1 - PAD - nx, 4 * cell + 10,
                  "{pink.b:K−C+의 25.7%를 K+C+로 오분류}\n{muted.s16:문맥이 맞으면 기억도 맞다고 읽는 경향}\n\n"
                  "상태별 F1: K+C+ 0.694 > K+C− 0.659\n> K−C− 0.563 > K−C+ 0.533\n\n"
                  "{muted.s16:Conflict 역할 제외 시 0.6050 (차이 CI [−0.0005, 0.0146], 0 포함)}",
                  size=15, lh=1.35))

    # (f) stability strip
    sy = y + h - 24
    f = [
        rect(x_l, sy, W - 2 * PAD, 18, fill="panel", r=2),
        text(x_l + 5, sy, 34, 18, "{lime.b:⑥ 안정성}", size=19, valign="m"),
        text(x_l + 40, sy, 160, 18, "20%·80% 선택 헤드 Jaccard\n{b:Context 0.920} · 전체 합집합 0.614", size=16, lh=1.3, valign="m"),
        text(x_l + 205, sy, 175, 18, "평가 B: 학습 122 vs 490질문\n{b:Macro-F1 0.6338 vs 0.6409} · 차이 CI [−0.0412, 0.0269]", size=16, lh=1.3, valign="m"),
        text(x_l + 385, sy, W - 2 * PAD - 390, 18, "{lime:→ 20% 라벨로 학습해도 80%와\n통계적 차이를 확인하지 못했다}", size=16, lh=1.3, valign="m"),
    ]
    return section("04 results", y, h, "04", "결과: 적은 헤드·적은 라벨로도 4-state를 읽는다", "RESULTS", [
        group("a macro-f1", a), group("b paired differences", b), group("c dimensions", c),
        group("d auroc", d), group("e confusion matrix", e), group("f stability", f),
    ])


# ---------------------------------------------------------------- 05 conclusion
def conclusion(y, h):
    lw_ = 300
    parts = [
        rect(X0, y, W, h, fill="black", line="lime", lw=0.8, r=3, name="frame"),
        text(X0 + PAD, y + 3, lw_, 7, "TAKE-HOME MESSAGE", size=14, color="lime", tracking=1),
        text(X0 + PAD, y + 10, lw_, 22, "답변을 만들기 전 한 번의 prefill에서,\n{lime:7–10개 헤드}만으로 K/C 4-state를 선형 판독할 수 있다.",
             size=23, bold=True, lh=1.25, name="takeaway"),
        text(X0 + PAD, y + 33, lw_, h - 35,
             "{muted:한계} L13·역할당 4개·세 스칼라는 같은 데이터셋의 선행 탐색(평가 질문 라벨 포함)으로 정했다.\n"
             "{muted:후속} 탐색에 쓰지 않은 데이터에서 재검증 · 4-state를 조건 신호로 쓰는 가중치 고정 추론 시점 개입",
             size=14, lh=1.4),
    ]
    rx = X0 + PAD + lw_ + 8
    rw = X1 - PAD - rx
    parts += [
        text(rx, y + 3, rw, h - 5,
             "{muted.b:참고문헌}\n"
             "[1] Kadavath et al., Language Models (Mostly) Know What They Know, 2022\n"
             "[2] Jin et al., Cutting Off the Head Ends the Conflict, Findings of ACL 2024\n"
             "[3] Li et al., Inference-Time Intervention, NeurIPS 2023\n"
             "[4] Zhao et al., Analysing the Residual Stream of LMs Under Knowledge Conflicts, MINT 2024\n"
             "[5] Mallen et al., When Not to Trust Language Models, ACL 2023\n"
             "[6] Zhao et al., Steering Knowledge Selection Behaviours via SAE, NAACL 2025\n"
             "{dim:과학기술정보통신부·IITP 생성AI 선도인재양성사업 (IITP-2026-RS-2026-25546026)}",
             size=13, color="muted", lh=1.32, name="references"),
    ]
    return group("05 conclusion", parts)


def build():
    return [
        header(),
        analogy(124, 158),
        method(286, 138),
        setup(428, 78),
        results(510, 258),
        conclusion(772, 55),
    ]
