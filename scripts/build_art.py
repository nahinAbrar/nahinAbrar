"""Builds every SVG used in the profile README, in a dark and a light version.

    pip install fonttools
    python scripts/build_art.py

Text is converted to outlines, because GitHub blocks web fonts inside images.
Edit the CONTENT section, run the script, commit the new files in assets/.
"""
import math
import random
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "assets"
OUT.mkdir(exist_ok=True)

# ------------------------------------------------------------------ CONTENT
TAGLINE = "I build for the web and teach machines to see."
BOX_A, BOX_B = "web developer 0.98", "vision researcher 0.97"
STACK = [
    ["JavaScript", "TypeScript", "Python", "C++"],
    ["React", "Next.js", "Tailwind", "Redux", "Figma"],
    ["Node.js", "Express", "MongoDB", "Redis", "Firebase"],
    ["PyTorch", "TensorFlow", "OpenCV", "YOLO"],
]
CARDS = {
    "rag": ("Paper RAG", ["Ask a research paper questions and", "get answers with the evidence."],
            "Python, Gemini, ChromaDB"),
    "leaf": ("Leaf Disease Detector", ["YOLOv5 and YOLOv8 spotting sick", "leaves. Best F1-score: 88%."],
             "Python, YOLOv5, YOLOv8"),
    "skate": ("Suburbia Skate", ["A skate shop with a live 3D board", "customizer."],
              "Next.js, Three.js, Prismic"),
    "academy": ("CodeLoom Academy", ["A full learning platform: courses,", "payments, live notifications."],
                "Next.js, MongoDB, Redis, Stripe"),
}
BUTTONS = {"portfolio": "Portfolio", "linkedin": "LinkedIn", "email": "Email me"}

# ------------------------------------------------------------------ THEMES
VIRIDIS = ["#440154", "#482878", "#3e4989", "#31688e", "#26828e",
           "#1f9e89", "#35b779", "#6ece58", "#b5de2b", "#fde725"]
THEMES = {
    "dark": dict(cell="#161b22", idle="#2b3440", ink="#e6edf3", mute="#8b949e", line="#30363d",
                 panel="#0f141b", a="#fde725", b="#ff8f5e", on_a="#1b1a00", on_b="#2a0f00",
                 flash="#ffffff", edge="#2b3440", spot="#ff8f5e", v0=0.0, v1=1.0),
    "light": dict(cell="#ebedf0", idle="#ccd3db", ink="#1f2328", mute="#59636e", line="#d1d9e0",
                  panel="#f9fafb", a="#440154", b="#bc3a12", on_a="#ffffff", on_b="#ffffff",
                  flash="#1f2328", edge="#d5dbe1", spot="#d9480f", v0=0.92, v1=0.08),
}


def viridis(t, th):
    """0..1 activation to a viridis colour. Light mode runs the map backwards."""
    t = th["v0"] + (th["v1"] - th["v0"]) * max(0.0, min(1.0, t))
    x = t * (len(VIRIDIS) - 1)
    i = min(int(x), len(VIRIDIS) - 2)
    p, q = ([int(c[k:k + 2], 16) for k in (1, 3, 5)] for c in (VIRIDIS[i], VIRIDIS[i + 1]))
    return "#" + "".join(f"{round(m + (n - m) * (x - i)):02x}" for m, n in zip(p, q))


def mix(c1, c2, t):
    p, q = ([int(c[k:k + 2], 16) for k in (1, 3, 5)] for c in (c1, c2))
    return "#" + "".join(f"{round(m + (n - m) * t):02x}" for m, n in zip(p, q))


# ------------------------------------------------------------------ HELPERS
FONT = TTFont(HERE / "fonts" / "DepartureMono.woff")
GLYPHS, CMAP, UPM = FONT.getGlyphSet(), FONT.getBestCmap(), FONT["head"].unitsPerEm


def width(s, size):
    return sum(GLYPHS[CMAP[ord(c)]].width for c in s) * size / UPM


def text(s, x, y, size, fill, anchor="start", extra=""):
    k = size / UPM
    x -= {"start": 0, "middle": 0.5, "end": 1}[anchor] * width(s, size)
    pen = SVGPathPen(GLYPHS, ntos=lambda v: f"{v:.2f}".rstrip("0").rstrip("."))
    for c in s:
        g = GLYPHS[CMAP[ord(c)]]
        g.draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
        x += g.width * k
    return f'<path fill="{fill}" {extra} d="{pen.getCommands()}"/>'


def cells(pts, p, ox=0, oy=0, s=None):
    """One path holding many square cells: smaller files than one rect each."""
    s = s or p * 0.8
    r = lambda v: f"{v:.1f}".rstrip("0").rstrip(".")
    return "".join(f"M{r(ox + c * p)} {r(oy + w * p)}h{r(s)}v{r(s)}h-{r(s)}z" for c, w in pts)


def svg(name, theme, w, h, title, css, body):
    still = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
    (OUT / f"{name}-{theme}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'role="img" aria-label="{title}"><title>{title}</title><style>{css}{still}</style>{body}</svg>\n')


# ------------------------------------------------------------------ HERO
def letter_mask():
    H, pts = 13, set()

    def add(col, f, w):
        pts.update((col + c, r) for r in range(H) for c in range(w) if f(c, r))

    n = lambda c, r: c < 3 or c > 6 or 0 <= c - round(r * 7 / 12) < 3
    a = lambda c, r: (r < 3 and 1 <= c <= 8 and not (r == 0 and c in (1, 8))) or (r > 1 and (c < 3 or c > 6)) or 6 <= r <= 8
    h = lambda c, r: c < 3 or c > 6 or 5 <= r <= 7
    col, spans = 0, []
    for f, w in ((n, 10), (a, 10), (h, 10), (lambda c, r: True, 3), (n, 10)):
        add(col, f, w)
        spans.append((col, col + w))
        col += w + 2
    return pts, spans, col - 2


def hero(theme):
    th, rnd = THEMES[theme], random.Random(21)
    p, cols, rows, k = 14.6, 60, 20, 5
    ox, oy = 2, 40
    mask, spans, total = letter_mask()
    dx, dy = (cols - total) // 2, 4
    mask = {(c + dx, r + dy) for c, r in mask}
    spans = [(a + dx, b + dx) for a, b in spans]

    cycle, start, step = 15.0, 0.4, 0.085
    blocks = {}
    for r in range(rows):
        for c in range(cols):
            if (c, r) in mask:
                v = 0.42 + 0.42 * (c / cols) + 0.16 * (1 - r / rows) + rnd.uniform(-.09, .09)
            else:
                near = sum(math.exp(-((c - x) ** 2 + (r - y) ** 2) / 2.6) for x in range(c - 3, c + 4)
                           for y in range(r - 3, r + 4) if (x, y) in mask)
                v = near * 0.036 + rnd.uniform(-.04, .03)
                if v < 0.075:
                    continue
            blocks.setdefault((r // k, c // k), {}).setdefault(round(v * 14) / 14, []).append((c, r))

    n_steps = (rows // k) * (cols // k)
    at = lambda t: f"{t / cycle * 100:.2f}%"
    frames = [f"0%{{opacity:0;transform:translate(0px,0px)}}{at(start - .01)}{{opacity:0;transform:translate(0px,0px)}}"]
    for i in range(n_steps):
        y, x = divmod(i, cols // k)
        frames.append(f"{at(start + i * step)}{{opacity:1;transform:translate({x * k * p:.1f}px,{y * k * p:.1f}px)}}")
    end = start + n_steps * step
    frames.append(f"{at(end)},100%{{opacity:0;transform:translate({(cols - k) * p:.1f}px,{(rows - k) * p:.1f}px)}}")

    css = (
        f".g{{animation:on {cycle}s linear infinite backwards}}"
        f".f{{opacity:0;animation:fl {cycle}s linear infinite}}"
        f"@keyframes on{{0%{{opacity:0}}.4%,86%{{opacity:1}}90%,100%{{opacity:0}}}}"
        f"@keyframes fl{{0%{{opacity:.9}}4%,100%{{opacity:0}}}}"
        f".k{{opacity:0;animation:k {cycle}s step-end infinite}}@keyframes k{{{''.join(frames)}}}"
        f".box{{stroke-dasharray:1;animation:dr {cycle}s cubic-bezier(.2,.8,.2,1) infinite backwards}}"
        f"@keyframes dr{{0%{{stroke-dashoffset:1;opacity:1}}5%{{stroke-dashoffset:0}}54%{{stroke-dashoffset:0;opacity:1}}57%,100%{{stroke-dashoffset:0;opacity:0}}}}"
        f".tag{{animation:tg {cycle}s linear infinite backwards}}"
        f"@keyframes tg{{0%,3%{{opacity:0}}4%,54%{{opacity:1}}57%,100%{{opacity:0}}}}")

    b = [text("conv2d(nahin, kernel=5, stride=5)", ox, 22, 16.5, th["mute"])]
    b.append(f'<path fill="{th["cell"]}" d="{cells([(c, r) for r in range(rows) for c in range(cols)], p, ox, oy)}"/>')
    b.append(f'<path fill="{th["idle"]}" d="{cells(sorted(mask), p, ox, oy)}"/>')
    for (br, bc), groups in sorted(blocks.items()):
        d = start + (br * (cols // k) + bc) * step
        # the glow around the letters is faded so the name stays readable
        fade = .45 if theme == "dark" else .74
        shade = lambda v: viridis(v, th) if v > .33 else mix(viridis(v, th), th["cell"], fade)
        inner = "".join(f'<path fill="{shade(v)}" d="{cells(q, p, ox, oy)}"/>' for v, q in sorted(groups.items()))
        lit = [q for q in sum(groups.values(), []) if q in mask]
        b.append(f'<g class="g" style="animation-delay:{d:.2f}s">{inner}</g>')
        if lit:
            b.append(f'<path class="f" style="animation-delay:{d:.2f}s" fill="{th["flash"]}" d="{cells(lit, p, ox, oy)}"/>')
    b.append(f'<g class="k"><rect x="{ox - 1.5}" y="{oy - 1.5}" width="{k * p}" height="{k * p}" fill="{th["ink"]}" '
             f'fill-opacity=".12" stroke="{th["ink"]}" stroke-width="2.5"/></g>')

    def box(c0, c1, label, colour, on, delay, below):
        x0, x1 = ox + (c0 - 1) * p - 1.5, ox + (c1 + 1) * p - 1.5
        y0, y1 = oy + (dy - 1) * p - 1.5, oy + (dy + 14) * p - 1.5
        tw, hh = width(label, 22) + 20, 2 * p
        tx, ty = (x1 - tw, y1) if below else (x0, y0 - hh)
        return (f'<rect class="box" style="animation-delay:{delay}s" pathLength="1" x="{x0:.1f}" y="{y0:.1f}" '
                f'width="{x1 - x0:.1f}" height="{y1 - y0:.1f}" fill="none" stroke="{colour}" stroke-width="3.5"/>'
                f'<g class="tag" style="animation-delay:{delay}s"><rect x="{tx - 1.75:.1f}" y="{ty:.1f}" '
                f'width="{tw + 3.5:.1f}" height="{hh:.1f}" fill="{colour}"/>{text(label, tx + 10, ty + 22, 22, on)}</g>')

    b.append(box(spans[0][0], spans[2][1], BOX_A, th["a"], th["on_a"], round(end + .2, 2), False))
    b.append(box(spans[2][0], spans[4][1], BOX_B, th["b"], th["on_b"], round(end + .7, 2), True))
    b.append(text(TAGLINE, 440, oy + rows * p + 48, 29, th["ink"], "middle"))
    svg("hero", theme, 880, 396, "NAHIN, drawn as a feature map. Detected: web developer, vision researcher.", css, "".join(b))


# ------------------------------------------------------------------ STACK
def stack(theme):
    th, rnd = THEMES[theme], random.Random(4)
    W, pitch, s, cycle = 880, 128, 26, 6
    pos = [[(W * (i + .5) / len(row), 18 + r * pitch) for i in range(len(row))] for r, row in enumerate(STACK)]
    css = (f".p{{stroke-dasharray:.22 2;stroke-dashoffset:.23;opacity:0;animation:p {cycle}s linear infinite}}"
           "@keyframes p{0%{stroke-dashoffset:.23;opacity:1}13%{stroke-dashoffset:-1;opacity:1}13.1%,100%{stroke-dashoffset:-1;opacity:0}}"
           f".n{{animation:n {cycle}s ease-out infinite}}@keyframes n{{0%{{transform:scale(1.45)}}12%,100%{{transform:scale(1)}}}}"
           ".n{transform-box:fill-box;transform-origin:center}")
    lines, pulses, nodes = [], [], []
    for r in range(len(STACK) - 1):
        for j, (x2, y2) in enumerate(pos[r + 1]):
            picks = set(rnd.sample(range(len(pos[r])), 2))
            for i, (x1, y1) in enumerate(pos[r]):
                d = f"M{x1:.0f} {y1 + 52}L{x2:.0f} {y2 - s / 2 - 4:.0f}"
                lines.append(d)
                if i in picks:
                    c = viridis(.35 + .55 * (r * 5 + j) / 18, th)
                    pulses.append(f'<path class="p" pathLength="1" style="animation-delay:{r * .95 + .15:.2f}s" stroke="{c}" d="{d}"/>')
    k = 0
    for r, row in enumerate(STACK):
        for (x, y), label in zip(pos[r], row):
            c = viridis(.35 + .6 * k / 17, th)
            k += 1
            nodes.append(f'<rect class="n" style="animation-delay:{r * .95:.2f}s" x="{x - s / 2:.1f}" y="{y - s / 2:.1f}" width="{s}" height="{s}" fill="{c}"/>')
            nodes.append(text(label, x, y + 40, 22, th["ink"], "middle"))
    body = (f'<path d="{"".join(lines)}" stroke="{th["edge"]}" stroke-width="1.2" fill="none"/>'
            f'<g fill="none" stroke-width="3">{"".join(pulses)}</g>{"".join(nodes)}')
    names = ", ".join(sum(STACK, []))
    svg("stack", theme, W, 18 + pitch * (len(STACK) - 1) + 52, f"My stack as a neural network: {names}", css, body)


# ------------------------------------------------------------------ CARDS
P, C, R = 10, 41, 17


def seq(pts, colour, t0, dt, cls="s"):
    return "".join(f'<path class="{cls}" style="animation-delay:{t0 + i * dt:.2f}s" fill="{colour}" d="{cells([q], P)}"/>'
                   for i, q in enumerate(pts))


def group(pts, colour, t, cls="s"):
    return f'<path class="{cls}" style="animation-delay:{t:.2f}s" fill="{colour}" d="{cells(pts, P)}"/>'


def art_rag(th):
    rnd = random.Random(7)
    lines = {r: [(c, r) for c in range(4, rnd.randint(12, 16))] for r in (2, 4, 6, 8, 10, 12, 14)}
    lines[4], lines[12] = [(c, 4) for c in range(4, 16)], [(c, 12) for c in range(4, 15)]
    x, y, z = viridis(.5, th), viridis(.72, th), viridis(.95, th)
    out = [f'<path fill="{th["idle"]}" d="{cells(sum(lines.values(), []), P)}"/>']
    out += [seq(lines[4], x, .3, .04), seq(lines[12], y, .7, .04)]
    out += [seq([(c, 4) for c in range(17, 23)] + [(22, 5), (22, 6)], x, 1.3, .06)]
    out += [seq([(c, 12) for c in range(16, 23)] + [(22, 11), (22, 10)], y, 1.3, .055)]
    out += [group([(c, r) for c in (21, 22, 23) for r in (7, 8, 9)], z, 1.9), seq([(c, 8) for c in range(24, 28)], z, 2.0, .06)]
    ans = [(c, r) for r, n in ((5, 9), (7, 8), (9, 9), (11, 5)) for c in range(29, 29 + n)]
    out += [f'<path fill="{th["idle"]}" d="{cells(ans, P)}"/>', seq(ans, z, 2.4, .045)]
    return "".join(out)


def art_leaf(th):
    rnd, leaf, vein = random.Random(3), [], []
    a = math.radians(-24)
    for r in range(R):
        for c in range(C):
            u = (c - 20) * math.cos(a) + (r - 8) * math.sin(a)
            v = -(c - 20) * math.sin(a) + (r - 8) * math.cos(a)
            t = (u + 11.5) / 23
            if 0 < t < 1 and abs(v) < 6.4 * math.sin(math.pi * t ** .85) ** .8:
                (vein if abs(v) < .55 else leaf).append((c, r, t, v))
            elif -5 < u <= -11.4 + 1 or (-16 < u <= -11 and abs(v) < .55):
                vein.append((c, r, 0, v))
    out = []
    green, stem = (.56, .34) if th["v0"] == 0 else (.2, .62)
    for c, r, t, v in leaf:
        out.append(f'<path fill="{viridis(green + .2 * t + rnd.uniform(-.06, .06), th)}" d="{cells([(c, r)], P)}"/>')
    out.append(f'<path fill="{viridis(stem, th)}" d="{cells([q[:2] for q in vein], P)}"/>')
    spots = [q[:2] for q in leaf if math.hypot(q[0] - 24, q[1] - 5) < 1.9 or math.hypot(q[0] - 16, q[1] - 11.4) < 1.3]
    out.append(f'<path class="s" style="animation-delay:.9s" fill="{th["spot"]}" d="{cells(spots, P)}"/>')
    out.append(f'<rect class="scan" x="69" y="0" width="3" height="168" fill="{th["ink"]}"/>')
    for x, y, w, h, t in ((209, 19, 70, 60, 1.6), (139, 99, 50, 40, 2.0)):
        out.append(f'<rect class="s" style="animation-delay:{t}s" x="{x}" y="{y}" width="{w}" height="{h}" fill="none" stroke="{th["ink"]}" stroke-width="3"/>')
    lab = width("diseased", 16.5) + 12
    out.append(f'<g class="s" style="animation-delay:1.8s"><rect x="279" y="17.5" width="{lab:.1f}" height="24" fill="{th["ink"]}"/>'
               f'{text("diseased", 285, 35, 16.5, th["panel"])}</g>')
    return "".join(out)


def art_skate(th):
    deck = [(c, r) for c in range(11, 30) for r in (7, 8)] + [(9, 6), (10, 6), (30, 6), (31, 6), (7, 5), (8, 5), (32, 5), (33, 5)] + [(10, 7), (9, 7), (30, 7), (31, 7), (8, 6), (32, 6)]
    grip = {q: viridis(.35 + .6 * (q[0] - 7) / 26, th) for q in deck}
    wheels = [(c, r) for c in (13, 14, 26, 27) for r in (10, 11)]
    trucks = [(c, 9) for c in (13, 14, 26, 27)]
    board = "".join(f'<path fill="{f}" d="{cells([q], P)}"/>' for q, f in grip.items())
    board += f'<path fill="{th["mute"]}" d="{cells(trucks, P)}"/><path fill="{th["ink"]}" d="{cells(wheels, P)}"/>'
    ground = [(c, 13) for c in range(0, 62) if c % 7 not in (5, 6)]
    wind = [(c, 4) for c in range(2, 6)] + [(c, 8) for c in range(1, 5)] + [(c, 11) for c in range(3, 8)]
    return (f'<g class="roll"><path fill="{th["idle"]}" d="{cells(ground, P)}"/></g>'
            f'<path class="wind" fill="{th["idle"]}" d="{cells(wind, P)}"/>'
            f'<g class="pop"><g class="flip">{board}</g></g>')


def art_academy(th):
    frame = [(c, r) for c in range(3, 22) for r in range(2, 13) if c in (3, 21) or r in (2, 12)]
    play = [(c, r) for r in range(4, 11) for c in range(9, 16 - 2 * abs(r - 7) + 1)]
    bar = [(c, 14) for c in range(3, 22)]
    out = [f'<path fill="{th["idle"]}" d="{cells(frame + bar, P)}"/>', f'<path fill="{viridis(.95, th)}" d="{cells(play, P)}"/>']
    out += [seq([q], viridis(.35 + .6 * i / 18, th), .3 + i * .17, 0) for i, q in enumerate(bar)]
    for i, (r, n) in enumerate(((2, 9), (5, 7), (8, 10), (11, 8), (14, 6))):
        tick, line = [(25, r)], [(c, r) for c in range(27, 27 + n)]
        out.append(f'<path fill="{th["idle"]}" d="{cells(tick + line, P)}"/>')
        out.append(group(tick + line, viridis(.4 + .13 * i, th), .7 + i * .72))
    return "".join(out)


def card(name, theme):
    th = THEMES[theme]
    title, desc, tags = CARDS[name]
    cyc = 8
    css = (f".s{{animation:s {cyc}s linear infinite backwards}}@keyframes s{{0%{{opacity:0}}1.5%,74%{{opacity:1}}78%,100%{{opacity:0}}}}")
    if name == "leaf":
        css += f".scan{{opacity:0;animation:sc {cyc}s linear infinite}}@keyframes sc{{0%{{opacity:1;transform:translateX(0)}}20%{{opacity:1;transform:translateX(270px)}}21%,100%{{opacity:0;transform:translateX(270px)}}}}"
    if name == "skate":
        css += (".roll{animation:rl 1.1s steps(7) infinite}@keyframes rl{to{transform:translateX(-70px)}}"
                ".wind{animation:w 1.1s steps(2) infinite}@keyframes w{50%{opacity:.25}}"
                ".pop{animation:pop 4s infinite}@keyframes pop{0%,45%{transform:translateY(0);animation-timing-function:cubic-bezier(.15,.7,.4,1)}"
                "58%{transform:translateY(-42px);animation-timing-function:cubic-bezier(.6,0,.85,.3)}71%,100%{transform:translateY(0)}}"
                ".flip{transform-box:fill-box;transform-origin:50% 50%;animation:fp 4s linear infinite}"
                "@keyframes fp{0%,48%{transform:scaleY(1)}58%{transform:scaleY(-1)}68%,100%{transform:scaleY(1)}}")
    W, H, top = 410, 300, R * P
    grid = cells([(c, r) for r in range(R) for c in range(C)], P)
    body = (f'<defs><clipPath id="c"><rect width="{W - 28}" height="{top}"/></clipPath></defs>'
            f'<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="6" fill="{th["panel"]}" stroke="{th["line"]}" stroke-width="1.5"/>'
            f'<g transform="translate(15 14) scale({(W - 28) / (C * P):.4f})"><path fill="{th["cell"]}" d="{grid}"/>'
            f'<g clip-path="url(#c2)">{ {"rag": art_rag, "leaf": art_leaf, "skate": art_skate, "academy": art_academy}[name](th) }</g></g>')
    body = body.replace('id="c"><rect width="%d"' % (W - 28), 'id="c2"><rect width="%d"' % (C * P - 2))
    body += text(title, 15, 204, 22, th["ink"])
    for i, line in enumerate(desc):
        body += text(line, 15, 230 + i * 20, 16.5, th["mute"])
    body += text(tags, 15, 282, 16.5, viridis(.7, th) if theme == "dark" else viridis(.6, th))
    svg(f"card-{name}", theme, W, H, f"{title}: {' '.join(desc)} {tags}", css, body)


# ------------------------------------------------------------------ BUTTONS
ICONS = {
    "portfolio": ["..#####", "....###", "...#.##", "..#...#", ".#....#", "#......", "......."],
    "linkedin": ["##.....", "##.....", "..#....", "...#...", "....#..", ".....##", ".....##"],
    "email": [".......", "#######", "##...##", "#.#.#.#", "#..#..#", "#######", "......."],
}


def button(name, theme):
    th, label = THEMES[theme], BUTTONS[name]
    w, h, main = round(width(label, 22) + 66), 46, name == "portfolio"
    ink = th["on_a"] if main else th["ink"]
    pts = [(c, r) for r, row in enumerate(ICONS[name]) for c, v in enumerate(row) if v == "#"]
    fill, line = (th["a"], th["a"]) if main else (th["panel"], th["line"])
    body = (f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="4" fill="{fill}" stroke="{line}" stroke-width="2"/>'
            f'<path fill="{ink}" d="{cells(pts, 3, 16, 12.5, 3)}"/>{text(label, 48, 30.5, 22, ink)}')
    svg(f"btn-{name}", theme, w, h, label, "", body)


if __name__ == "__main__":
    for t in THEMES:
        hero(t)
        stack(t)
        for n in CARDS:
            card(n, t)
        for n in BUTTONS:
            button(n, t)
    for f in sorted(OUT.glob("*.svg")):
        print(f"{f.stat().st_size / 1024:6.1f} KB  {f.name}")
