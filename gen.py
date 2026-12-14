#!/usr/bin/env python3
"""Generates every visual component of the profile README (dark teal + sakura-rose, manga-panel layouts)."""
import html, math, os, random, sys, textwrap

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "scripts"))
import update_stats  # noqa: E402

OUT = sys.argv[1] if len(sys.argv) > 1 else "assets"
os.makedirs(OUT, exist_ok=True)

BG = "#0D1117"; PANEL = "#0B1418"; INK = "#070B0F"; LINE = "#164040"; DEEP = "#0F2626"
TEAL = "#00C9A7"; TEAL2 = "#00A388"; TEAL3 = "#0A7A68"; TEAL4 = "#135A50"; TEAL5 = "#1B3F3B"
SOFT = "#88DDCC"; TEXT = "#CFEFE8"; BODY = "#8FB8B0"; DIM = "#5C7C7A"; WHITE = "#E6FFFA"
ROSE = "#F28FAD"; ROSE2 = "#B45F7C"; ROSEDEEP = "#2A151E"
FONT = "'JetBrains Mono','SF Mono','Fira Code',Consolas,'DejaVu Sans Mono',monospace"
JP = "'Noto Sans JP','Noto Sans CJK JP','Hiragino Kaku Gothic ProN','Yu Gothic','Meiryo',sans-serif"
E = html.escape

DEFS = f"""
<filter id="glow" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="3" result="b"/>
  <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<filter id="softglow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="7" result="b"/>
  <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<linearGradient id="fade" x1="0" x2="1"><stop offset="0" stop-color="{TEAL}" stop-opacity="0.9"/><stop offset="1" stop-color="{TEAL}" stop-opacity="0"/></linearGradient>
<linearGradient id="fadeR" x1="1" x2="0"><stop offset="0" stop-color="{TEAL}" stop-opacity="0.9"/><stop offset="1" stop-color="{TEAL}" stop-opacity="0"/></linearGradient>
<pattern id="ht" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(30)"><circle cx="4.5" cy="4.5" r="1.5" fill="{TEAL}" fill-opacity="0.55"/></pattern>
<pattern id="htr" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(30)"><circle cx="4.5" cy="4.5" r="1.5" fill="{ROSE}" fill-opacity="0.5"/></pattern>
"""

def svg(name, w, h, body, title, extra="", bg=None):
    bgr = f'<rect width="{w}" height="{h}" fill="{bg}"/>' if bg else ""
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none" '
         f'role="img" aria-label="{E(title)}" font-family="{FONT}"><title>{E(title)}</title>'
         f'<defs>{DEFS}{extra}</defs>{bgr}{body}</svg>')
    open(os.path.join(OUT, name), "w", encoding="utf-8").write(s)

def wrap(text, width, x, y, lh, size, fill, extra=""):
    ls = textwrap.wrap(text, width)
    return "".join(f'<text x="{x}" y="{y+i*lh}" font-size="{size}" fill="{fill}" {extra}>{E(l)}</text>' for i, l in enumerate(ls)), len(ls)

def para(x, y, w, h, sk=10):  # parallelogram points
    return f"{x+sk},{y} {x+w+sk},{y} {x+w},{y+h} {x},{y+h}"

def cut(x, y, w, h, tl=0, tr=0, br=0, bl=0):  # rectangle with chamfered corners
    return (f"M{x+tl} {y} H{x+w-tr} L{x+w} {y+tr} V{y+h-br} L{x+w-br} {y+h} H{x+bl} L{x} {y+h-bl} V{y+tl} Z")

def speed_lines(cx, cy, n, r_in, r_out, seed, tip="out", cols=((WHITE, .10), (TEAL, .22)), wmin=.004, wmax=.018):
    rng = random.Random(seed); out = ""
    for i in range(n):
        a = 2 * math.pi * i / n + rng.uniform(-.03, .03)
        hw = rng.uniform(wmin, wmax)
        ri = r_in * rng.uniform(.95, 1.25); ro = r_out * rng.uniform(.8, 1.3)
        col, op = cols[rng.randrange(len(cols))]
        if tip == "out":   # wide at inner radius, thin point outward (burst)
            p = [(cx + ri * math.cos(a - hw), cy + ri * math.sin(a - hw)), (cx + ri * math.cos(a + hw), cy + ri * math.sin(a + hw)),
                 (cx + ro * math.cos(a), cy + ro * math.sin(a))]
        else:              # wide at outer radius, thin point inward (focus lines)
            p = [(cx + ro * math.cos(a - hw), cy + ro * math.sin(a - hw)), (cx + ro * math.cos(a + hw), cy + ro * math.sin(a + hw)),
                 (cx + ri * math.cos(a), cy + ri * math.sin(a))]
        out += f'<polygon points="{" ".join(f"{px:.1f},{py:.1f}" for px, py in p)}" fill="{col}" fill-opacity="{op}"/>'
    return out

PETAL = "M0,-7 C5,-7 8,-2 6,3 C5,6 2,8 0,6 C-2,8 -5,6 -6,3 C-8,-2 -5,-7 0,-7Z"
def petals(n, w, h, seed, op=.75, size=(.7, 1.3)):
    rng = random.Random(seed); out = ""
    for _ in range(n):
        x = rng.uniform(0, w); dx = rng.uniform(-160, -40); dur = rng.uniform(9, 18); s = rng.uniform(*size)
        col = ROSE if rng.random() < .8 else SOFT
        out += (f'<g opacity="{op*rng.uniform(.5,1):.2f}"><animateTransform attributeName="transform" type="translate" '
                f'values="{x:.0f},-20;{x+dx:.0f},{h+20}" dur="{dur:.1f}s" begin="-{rng.uniform(0,dur):.1f}s" repeatCount="indefinite"/>'
                f'<g><animateTransform attributeName="transform" type="rotate" from="0" to="{rng.choice([-1,1])*360}" dur="{rng.uniform(4,8):.1f}s" repeatCount="indefinite"/>'
                f'<path d="{PETAL}" fill="{col}" transform="scale({s:.2f})"/></g></g>')
    return out

# ════════════════════════ 1. HERO ════════════════════════
def hero():
    W, H = 1000, 480
    cx, cy = 770, 232
    # constellation inside the moon
    nodes = [(-58, -44), (-20, -70), (34, -52), (62, -6), (40, 48), (-12, 66), (-56, 30), (-30, -8), (14, 4)]
    links = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 0), (7, 8), (0, 7), (2, 8), (4, 8), (6, 7), (1, 7), (3, 8)]
    cons = "".join(f'<line x1="{nodes[a][0]}" y1="{nodes[a][1]}" x2="{nodes[b][0]}" y2="{nodes[b][1]}" stroke="{TEAL}" stroke-opacity=".45"/>' for a, b in links)
    dots = "".join(f'<circle cx="{x}" cy="{y}" r="{3.5 if i in (7,8) else 2.6}" fill="{ROSE if i == 8 else WHITE}" filter="url(#glow)">'
                   f'<animate attributeName="opacity" values="1;.35;1" dur="{2+i*.37:.1f}s" repeatCount="indefinite"/></circle>' for i, (x, y) in enumerate(nodes))
    kan = "".join(f'<text x="948" y="{78+i*54}" font-size="40" font-family="{JP}" font-weight="800" text-anchor="middle" fill="none" stroke="{TEAL}" stroke-opacity=".32" stroke-width="1.2">{c}</text>' for i, c in enumerate("人工知能"))
    chips = ""
    cxp = 66
    for i, (t, c) in enumerate([("AI ENGINEER", TEAL), ("FULL-STACK DEV", ROSE), ("DATA SCIENTIST", TEAL)]):
        w = len(t) * 9.2 + 34
        chips += (f'<polygon points="{para(cxp, 338, w, 30)}" fill="{DEEP if c == TEAL else ROSEDEEP}" stroke="{c}" stroke-opacity=".85"/>'
                  f'<text x="{cxp+w/2+5:.0f}" y="358" font-size="12.5" font-weight="700" fill="{c}" text-anchor="middle" letter-spacing="2">{t}</text>')
        cxp += w + 18
    unit = "AI ENGINEER  ◆  FULL STACK  ◆  DATA SCIENCE  ◆  THINK  ◆  BUILD  ◆  SOLVE  ◆      "
    ul = len(unit) * 11.4
    tick = "".join(f'<text x="{k*ul:.0f}" y="459" font-size="12" fill="{SOFT}" letter-spacing="3.6" textLength="{ul:.0f}" lengthAdjust="spacing">{E(unit)}</text>' for k in range(3))
    body = f"""
    <rect width="{W}" height="{H}" fill="url(#bgg)"/>
    <rect x="0" y="240" width="470" height="240" fill="url(#ht)" mask="url(#htm)"/>
    <g><animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="260s" repeatCount="indefinite"/>
       {speed_lines(cx, cy, 70, 128, 640, 11, 'out')}</g>
    <circle cx="{cx}" cy="{cy}" r="190" fill="url(#halo)"/>
    <ellipse cx="{cx}" cy="{cy}" rx="196" ry="52" transform="rotate(-22 {cx} {cy})" stroke="{TEAL}" stroke-opacity=".35"/>
    <circle cx="{cx}" cy="{cy}" r="124" fill="url(#moon)" stroke="{TEAL}" stroke-opacity=".75" stroke-width="1.5"/>
    <circle cx="{cx}" cy="{cy}" r="108" stroke="{TEAL}" stroke-opacity=".25" stroke-dasharray="3 6"/>
    <g transform="translate({cx},{cy})" clip-path="url(#mc)">{cons}{dots}</g>
    <circle r="5" fill="{ROSE}" filter="url(#glow)"><animateMotion dur="9s" repeatCount="indefinite" path="M{cx-196*math.cos(math.radians(22))+0} {cy+196*math.sin(math.radians(22))} A 196 52 -22 1 1 {cx+196*math.cos(math.radians(22))} {cy-196*math.sin(math.radians(22))} A 196 52 -22 1 1 {cx-196*math.cos(math.radians(22))} {cy+196*math.sin(math.radians(22))}"/></circle>
    {kan}
    <polygon points="{para(60, 40, 330, 26, 8)}" fill="{ROSEDEEP}" stroke="{ROSE}" stroke-opacity=".7"/>
    <text x="226" y="58" font-size="11" fill="{ROSE}" text-anchor="middle" letter-spacing="3">VOL.01 · <tspan font-family="{JP}">第一話</tspan> · PORTFOLIO</text>
    <g transform="translate(62,170) skewX(-8)">
      <text x="5" y="5" font-size="112" font-weight="900" fill="none" stroke="{TEAL}" stroke-width="1.6" stroke-opacity=".75" letter-spacing="2">AASHIF</text>
      <text font-size="112" font-weight="900" fill="{WHITE}" letter-spacing="2">AASHIF</text></g>
    <g transform="translate(62,268) skewX(-8)">
      <text x="5" y="5" font-size="112" font-weight="900" fill="none" stroke="{ROSE}" stroke-width="1.6" stroke-opacity=".7" letter-spacing="2">SHADIN</text>
      <text font-size="112" font-weight="900" fill="{TEAL}" filter="url(#glow)" letter-spacing="2">SHADIN</text></g>
    <polygon points="{para(66, 290, 150, 5, 18)}" fill="{ROSE}"/>
    <polygon points="{para(232, 290, 60, 5, 18)}" fill="{TEAL}"/>
    {chips}
    <clipPath id="ty"><rect x="64" y="388" height="26" width="0"><animate attributeName="width" from="0" to="380" dur="2.2s" begin="0.5s" fill="freeze"/></rect></clipPath>
    <text x="66" y="407" font-size="17" fill="{WHITE}" clip-path="url(#ty)"><tspan fill="{TEAL}">&gt;</tspan> Think. Build. Solve. <tspan fill="{ROSE}" font-family="{JP}" font-size="13"> 考え、創り、解く</tspan></text>
    <rect x="410" y="391" width="9" height="19" fill="{TEAL}" opacity="0"><animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;.01;.5;.51;1" dur="1.1s" begin="2.8s" repeatCount="indefinite"/></rect>
    <g opacity=".9">{petals(16, W, H, 4)}</g>
    <polygon points="0,436 {W},428 {W},{H} 0,{H}" fill="{INK}"/>
    <line x1="0" y1="436" x2="{W}" y2="428" stroke="{TEAL}" stroke-opacity=".8" stroke-width="1.5"/>
    <clipPath id="tk"><rect x="0" y="440" width="{W}" height="40"/></clipPath>
    <g clip-path="url(#tk)"><g><animateTransform attributeName="transform" type="translate" from="0 0" to="{-ul:.0f} 0" dur="26s" repeatCount="indefinite"/>{tick}</g></g>
    <g stroke="{TEAL}" stroke-opacity=".6" stroke-width="1.5"><path d="M22 40 V22 H40"/><path d="M{W-40} 22 H{W-22} V40"/></g>
    """
    extra = f"""
    <linearGradient id="bgg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{BG}"/><stop offset=".6" stop-color="#0A1517"/><stop offset="1" stop-color="#0B1D1D"/></linearGradient>
    <radialGradient id="halo"><stop offset="0" stop-color="{TEAL}" stop-opacity=".22"/><stop offset="1" stop-color="{TEAL}" stop-opacity="0"/></radialGradient>
    <radialGradient id="moon" cx=".35" cy=".3" r=".9"><stop offset="0" stop-color="#14403d"/><stop offset="1" stop-color="{INK}"/></radialGradient>
    <clipPath id="mc"><circle r="122"/></clipPath>
    <linearGradient id="hg" x1="0" y1="1" x2="1" y2="0"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>
    <mask id="htm"><rect y="240" width="470" height="240" fill="url(#hg)"/></mask>
    """
    svg("hero.svg", W, H, body, "Aashif Shadin — AI Engineer, Full Stack Developer, Data Scientist", extra)

# ════════════════════════ 2. QUOTE SPLASH ════════════════════════
def quote():
    W, H = 1000, 360
    cx, cy = 500, 180
    inf = "M500 180 C 560 110, 650 110, 650 180 C 650 250, 560 250, 500 180 C 440 110, 350 110, 350 180 C 350 250, 440 250, 500 180 Z"
    body = f"""
    <rect width="{W}" height="{H}" fill="{INK}"/>
    <rect x="0" y="0" width="300" height="{H}" fill="url(#ht)" mask="url(#mL)"/>
    <rect x="700" y="0" width="300" height="{H}" fill="url(#htr)" mask="url(#mR)"/>
    <g><animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="-360 {cx} {cy}" dur="300s" repeatCount="indefinite"/>
       {speed_lines(cx, cy, 120, 340, 900, 5, 'in', cols=((WHITE, .13), (TEAL, .26), (ROSE, .18)), wmin=.003, wmax=.016)}</g>
    <path d="{inf}" stroke="{TEAL}" stroke-opacity=".10" stroke-width="46" transform="translate(0,-4) scale(1,1)"/>
    <path d="{inf}" stroke="{TEAL}" stroke-width="2" stroke-opacity=".9" stroke-dasharray="120 700" filter="url(#glow)" transform="translate(0,-6)">
       <animate attributeName="stroke-dashoffset" from="0" to="-820" dur="6s" repeatCount="indefinite"/></path>
    <text x="500" y="58" font-size="13" fill="{ROSE}" text-anchor="middle" font-family="{JP}" letter-spacing="4">生きている限り、チャンスは無限にある</text>
    <g transform="translate(500,148) skewX(-8)" text-anchor="middle">
      <text font-size="40" font-weight="900" fill="{WHITE}" letter-spacing="1">AS LONG AS YOU'RE ALIVE,</text></g>
    <g transform="translate(500,208) skewX(-8)" text-anchor="middle">
      <text font-size="40" font-weight="900" fill="{WHITE}" letter-spacing="1">THERE ARE <tspan fill="{TEAL}" filter="url(#glow)">INFINITE</tspan> CHANCES.</text></g>
    <polygon points="{para(374, 222, 244, 5, 14)}" fill="{TEAL}" fill-opacity=".9"><animate attributeName="fill-opacity" values=".9;.35;.9" dur="3s" repeatCount="indefinite"/></polygon>
    <path d="M700 276 H800" stroke="{ROSE}" stroke-width="2"/>
    <text x="812" y="281" font-size="13" fill="{ROSE}" letter-spacing="4" font-weight="700">LUFFY</text>
    <text x="48" y="{H-30}" font-size="11" fill="{DIM}" letter-spacing="3">// ROOKIE.<tspan fill="{TEAL}">EXE</tspan> IS STILL RUNNING</text>
    <text x="{W-48}" y="{H-30}" font-size="30" fill="none" stroke="{TEAL}" stroke-opacity=".45" text-anchor="end" font-family="{JP}" font-weight="800">∞</text>
    <g stroke="{TEAL}" stroke-opacity=".55" stroke-width="1.5"><path d="M22 40 V22 H40"/><path d="M{W-40} {H-22} H{W-22} V{H-40}"/></g>
    """
    extra = f"""
    <linearGradient id="gl" x1="0" x2="1"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>
    <linearGradient id="gr" x1="1" x2="0"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>
    <mask id="mL"><rect width="300" height="{H}" fill="url(#gl)"/></mask><mask id="mR"><rect x="700" width="300" height="{H}" fill="url(#gr)"/></mask>
    """
    svg("quote.svg", W, H, body, '"As long as you\'re alive, there are infinite chances." — Luffy', extra)

# ════════════════════════ 3. SECTION HEADS ════════════════════════
def sechead(fn, chap, title, kanji, sub, right=False):
    W, H = 1000, 104
    gx = W if right else 0
    anchor = "end" if right else "start"
    kx = 0 if not right else W
    kan = f'<text x="{W-6 if not right else 6}" y="94" font-size="104" font-weight="900" font-family="{JP}" text-anchor="{"end" if not right else "start"}" fill="none" stroke="{TEAL}" stroke-opacity=".22" stroke-width="1.3">{kanji}</text>'
    tx = 2 if not right else W - 10
    grad = "fade" if not right else "fadeR"
    body = f"""
    {kan}
    <text x="{tx}" y="26" font-size="11" fill="{ROSE}" letter-spacing="5" text-anchor="{anchor}">CHAPTER {chap}</text>
    <g transform="translate({tx},64) skewX(-8)"><text font-size="34" font-weight="900" fill="{WHITE}" letter-spacing="7" text-anchor="{anchor}">{title}</text></g>
    <text x="{tx}" y="86" font-size="12" fill="{DIM}" text-anchor="{anchor}">// {E(sub)}</text>
    <path d="M0 99 H{W}" stroke="{LINE}"/><path d="M{0 if not right else W-360} 99 H{360 if not right else W}" stroke="url(#{grad})" stroke-width="2"/>
    <polygon points="{para(0 if not right else W-24, 95, 18, 8, 6)}" fill="{ROSE}"/>
    <circle cy="99" r="3" fill="{TEAL}" filter="url(#glow)"><animate attributeName="cx" values="{0 if not right else W};{W if not right else 0}" dur="7s" repeatCount="indefinite"/></circle>
    """
    svg(fn, W, H, body, f"Chapter {chap}: {title}", bg=BG)

# ════════════════════════ 4. PLAYER CARD (ABOUT) ════════════════════════
def profile():
    W, H = 1000, 480
    hexp = lambda r, a0=-90: " ".join(f"{r*math.cos(math.radians(a0+60*k)):.1f},{r*math.sin(math.radians(a0+60*k)):.1f}" for k in range(6))
    rows = [("ORIGIN", "Coimbatore, Tamilnadu, India"), ("EDUCATION", "B.Tech — AI & Data Science"), ("VOICE", "Tamil · English · Hindi · Urdu · Malayalam")]
    info = ""
    for i, (k, v) in enumerate(rows):
        y = 312 + i * 40
        info += f'<text x="26" y="{y}" font-size="9.5" fill="{DIM}" letter-spacing="3">{k}</text><text x="26" y="{y+17}" font-size="11" fill="{TEXT}">{E(v)}</text>'
    moves = ["Intelligent Systems & Agentic AI", "Full Stack Web Engineering", "Machine Learning Pipelines",
             "Data Science & Predictive Analytics", "Scalable Backend Architecture"]
    mv = ""
    for i, m in enumerate(moves):
        y = 62 + i * 29
        mv += (f'<polygon points="{para(372, y, 606, 24, 12)}" fill="{DEEP if i % 2 == 0 else ROSEDEEP}" stroke="{LINE if i % 2 == 0 else ROSE2}" stroke-opacity=".7"/>'
               f'<text x="396" y="{y+17}" font-size="11" font-weight="800" fill="{TEAL if i % 2 == 0 else ROSE}">{i+1:02d}</text>'
               f'<text x="428" y="{y+17}" font-size="13.5" fill="{WHITE}">{E(m)}</text>'
               f'<path d="M952 {y+7} l8 5 l-8 5" stroke="{TEAL if i % 2 == 0 else ROSE}" stroke-width="1.8"/>')
    bio = ("I build systems that think, from intelligent recruitment engines and explainable AI models to "
           "AI-powered developer tools and data-driven forecasting platforms. Engineering software that is "
           "not just functional but meaningful.")
    bt, bn = wrap(bio, 62, 408, 308, 25, 14.5, TEXT, 'font-style="italic"')
    body = f"""
    <!-- player card -->
    <path d="{cut(0.5,0.5,329,H-1,0,30,0,30)}" fill="{PANEL}" stroke="{LINE}"/>
    <path d="M0.5 0.5 H110" stroke="{TEAL}" stroke-width="2.5"/>
    <rect x="1" y="1" width="328" height="170" fill="url(#ht)" mask="url(#cm)" opacity=".5"/>
    <text x="26" y="34" font-size="11" font-weight="800" fill="{TEAL}" letter-spacing="4">CHARACTER FILE</text>
    <text x="304" y="34" font-size="11" fill="{ROSE}" text-anchor="end" letter-spacing="2">No.001</text>
    <g transform="translate(165,128)">
      <polygon points="{hexp(78)}" stroke="{ROSE}" stroke-opacity=".55" stroke-dasharray="4 6"><animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="40s" repeatCount="indefinite"/></polygon>
      <polygon points="{hexp(62)}" fill="{DEEP}" stroke="{TEAL}" stroke-width="2" filter="url(#glow)"/>
      <polygon points="{hexp(50)}" stroke="{TEAL}" stroke-opacity=".35"/>
      <text y="14" font-size="40" font-weight="900" text-anchor="middle" fill="{WHITE}">AS</text></g>
    <text x="165" y="242" font-size="16" font-weight="800" fill="{WHITE}" text-anchor="middle" letter-spacing="1.5">AASHIF SHADIN K N</text>
    <polygon points="{para(48, 252, 234, 22, 8)}" fill="{DEEP}" stroke="{TEAL}" stroke-opacity=".6"/>
    <text x="173" y="267" font-size="10.5" fill="{TEAL}" text-anchor="middle" letter-spacing="2.5" font-weight="700">AI ENGINEER × FULL STACK</text>
    {info}
    <polygon points="{para(26, 436, 270, 28, 10)}" fill="{ROSEDEEP}" stroke="{ROSE}" stroke-opacity=".9"/>
    <circle cx="48" cy="450" r="4" fill="{ROSE}"><animate attributeName="opacity" values="1;.2;1" dur="1.6s" repeatCount="indefinite"/></circle>
    <text x="62" y="454" font-size="10" fill="{ROSE}" letter-spacing="1.2" font-weight="700">OPEN TO INTERNSHIPS &amp; COLLABS</text>

    <!-- signature moves -->
    <text x="372" y="34" font-size="11" font-weight="800" fill="{TEAL}" letter-spacing="4">SIGNATURE MOVES</text>
    <text x="548" y="34" font-size="12" fill="{ROSE}" font-family="{JP}" font-weight="700">必殺技</text>
    <path d="M630 29 H978" stroke="url(#fade)" stroke-width="1.5"/>
    {mv}

    <!-- speech bubble -->
    <path d="M372 {262+34} L346 {262+62} L372 {262+78}" fill="{PANEL}" stroke="{TEAL}" stroke-opacity=".7"/>
    <path d="{cut(372.5,262.5,606,H-263,0,26,0,0)}" fill="{PANEL}" stroke="{TEAL}" stroke-opacity=".7"/>
    <rect x="373" y="296" width="4" height="1" fill="{PANEL}"/>
    <rect x="720" y="263" width="258" height="120" fill="url(#htr)" mask="url(#bm)" opacity=".55"/>
    <text x="392" y="312" font-size="64" font-weight="900" font-family="Georgia,serif" fill="{ROSE}" fill-opacity=".35">&#8220;</text>
    {wrap(bio, 62, 424, 318, 25, 14.5, TEXT, 'font-style="italic"')[0]}
    <text x="424" y="{318+bn*25+16}" font-size="11" fill="{DIM}" letter-spacing="3">— THINK. BUILD. SOLVE.</text>
    <path d="M424 {318+bn*25+6} H540" stroke="{ROSE}" stroke-width="1.5"/>
    """
    extra = f"""
    <linearGradient id="g1" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>
    <mask id="cm"><rect width="330" height="170" fill="url(#g1)"/></mask>
    <linearGradient id="g2" x1="1" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>
    <mask id="bm"><rect x="720" y="263" width="258" height="120" fill="url(#g2)"/></mask>
    """
    svg("profile.svg", W, H, body, "Character file: Aashif Shadin K N — AI engineer and full stack developer, B.Tech AI & Data Science, Coimbatore. Open to internships and collaborations.", extra)

# ════════════════════════ 5. ARSENAL (BENTO) ════════════════════════
STACK = {
    "LANGUAGES": ("言語", [("Python", 5), ("Java", 4), ("SQL", 4), ("JavaScript", 3), ("C / C++", 2)]),
    "AI / ML": ("人工知能", [("Scikit-Learn", 4), ("OpenAI API", 4), ("TensorFlow", 3), ("LangChain", 3), ("SHAP / XAI", 3), ("PyTorch", 2)]),
    "FULL STACK": ("全栈", [("FastAPI", 4), ("React", 3), ("Docker", 3), ("Node.js", 2)]),
    "DATA": ("分析", [("Pandas", 5), ("Jupyter", 5), ("NumPy", 4), ("Matplotlib", 4), ("Seaborn", 3)]),
    "DATABASES": ("基盤", [("PostgreSQL", 4), ("MySQL", 3), ("Redis / Vector DB", 1)]),
    "TOOLS": ("道具", [("Git", 5), ("GitHub", 5), ("VS Code", 5), ("Linux", 3), ("Postman", 3)]),
}
LV = {5: TEAL, 4: TEAL2, 3: TEAL3, 2: TEAL4, 1: TEAL5}

def segbar(x, y, w, lv, col=None, h=8):
    seg = (w - 4 * 4) / 5; o = ""
    for k in range(5):
        sx = x + k * (seg + 4)
        c = (col or LV[lv]) if k < lv else TEAL5
        o += f'<polygon points="{para(sx, y, seg-3, h, 3)}" fill="{c}" fill-opacity="{1 if k < lv else .5}"/>'
    return o

def arsenal():
    W, H = 1000, 626
    cells = {}
    def cell(key, x, y, w, h, cuts, accent=TEAL, vertical=True):
        kan, items = STACK[key]
        o = f'<path d="{cut(x+.5,y+.5,w-1,h-1,*cuts)}" fill="{PANEL}" stroke="{LINE}"/>'
        o += f'<path d="M{x+.5} {y+.5} h70" stroke="{accent}" stroke-width="2.5"/>'
        o += f'<text x="{x+w-14}" y="{y+h-12}" font-size="70" font-weight="900" font-family="{JP}" text-anchor="end" fill="none" stroke="{accent}" stroke-opacity=".12" stroke-width="1.2">{kan[0]}</text>'
        o += f'<text x="{x+22}" y="{y+32}" font-size="12" font-weight="800" fill="{accent}" letter-spacing="3.5">{key}</text>'
        o += f'<text x="{x+w-22}" y="{y+32}" font-size="10" fill="{DIM}" text-anchor="end">{len(items):02d}</text>'
        rh = 30 if h > 200 else 28
        for i, (name, lv) in enumerate(items):
            yy = y + 58 + i * rh
            o += f'<text x="{x+22}" y="{yy+9}" font-size="12.5" fill="{WHITE if lv >= 4 else TEXT}">{E(name)}</text>'
            o += segbar(x + w - 22 - 104, yy, 104, lv, ROSE if accent == ROSE and lv >= 4 else None)
        return o
    o = ""
    o += cell("LANGUAGES", 0, 0, 300, 274, (0, 0, 0, 24))
    o += cell("AI / ML", 316, 0, 368, 274, (0, 0, 0, 0), accent=ROSE)
    o += cell("FULL STACK", 0, 290, 300, 220, (0, 0, 24, 0))
    o += cell("DATA", 316, 290, 368, 220, (24, 0, 0, 0))
    o += cell("DATABASES", 700, 290, 300, 220, (0, 24, 0, 0), accent=ROSE)
    # radar
    rx, ry, R = 850, 158, 86
    vals = [sum(l for _, l in v[1]) / len(v[1]) for v in STACK.values()]
    labs = ["LANG", "AI/ML", "STACK", "DATA", "DB", "TOOLS"]
    ang = lambda k: math.radians(-90 + 60 * k)
    ring = lambda r: " ".join(f"{rx+r*math.cos(ang(k)):.1f},{ry+r*math.sin(ang(k)):.1f}" for k in range(6))
    poly = " ".join(f"{rx+R*v/5*math.cos(ang(k)):.1f},{ry+R*v/5*math.sin(ang(k)):.1f}" for k, v in enumerate(vals))
    o += f'<path d="{cut(700.5,.5,299,273,0,24,0,0)}" fill="{PANEL}" stroke="{LINE}"/><path d="M700.5 .5 h70" stroke="{TEAL}" stroke-width="2.5"/>'
    o += f'<text x="722" y="32" font-size="12" font-weight="800" fill="{TEAL}" letter-spacing="3.5">POWER LEVEL</text>'
    for r in (R * .2, R * .4, R * .6, R * .8, R):
        o += f'<polygon points="{ring(r)}" stroke="{LINE}" stroke-opacity="{.9 if r == R else .5}"/>'
    for k in range(6):
        o += f'<line x1="{rx}" y1="{ry}" x2="{rx+R*math.cos(ang(k)):.1f}" y2="{ry+R*math.sin(ang(k)):.1f}" stroke="{LINE}" stroke-opacity=".7"/>'
        lx, ly = rx + (R + 18) * math.cos(ang(k)), ry + (R + 18) * math.sin(ang(k))
        o += f'<text x="{lx:.0f}" y="{ly+4:.0f}" font-size="9.5" fill="{BODY}" text-anchor="middle" letter-spacing="1">{labs[k]}</text>'
    o += f'<polygon points="{poly}" fill="{TEAL}" fill-opacity=".22" stroke="{TEAL}" stroke-width="2" filter="url(#glow)"><animate attributeName="fill-opacity" values=".15;.32;.15" dur="4s" repeatCount="indefinite"/></polygon>'
    for k, v in enumerate(vals):
        o += f'<circle cx="{rx+R*v/5*math.cos(ang(k)):.1f}" cy="{ry+R*v/5*math.sin(ang(k)):.1f}" r="3.5" fill="{ROSE}"/>'
    # tools strip
    ty = 526
    kan, items = STACK["TOOLS"]
    o += f'<path d="{cut(.5,ty+.5,999,H-ty-1,24,0,24,0)}" fill="{PANEL}" stroke="{LINE}"/><path d="M24.5 {ty+.5} h70" stroke="{TEAL}" stroke-width="2.5"/>'
    o += f'<text x="30" y="{ty+34}" font-size="12" font-weight="800" fill="{TEAL}" letter-spacing="3.5">TOOLS</text><text x="30" y="{ty+54}" font-size="10" fill="{DIM}" font-family="{JP}">道具</text>'
    for i, (name, lv) in enumerate(items):
        x = 170 + i * 166
        o += f'<polygon points="{para(x, ty+22, 150, 54, 8)}" fill="{DEEP}" stroke="{LV[lv]}" stroke-opacity=".8"/>'
        o += f'<text x="{x+20}" y="{ty+46}" font-size="13" fill="{WHITE}" font-weight="700">{E(name)}</text>'
        o += segbar(x + 18, ty + 58, 110, lv, h=6)
    o += f'<text x="{W-24}" y="{ty+30}" font-size="9.5" fill="{DIM}" text-anchor="end"></text>'
    svg("arsenal.svg", W, H, o, "Arsenal: languages, AI/ML, full stack, data, databases and tools with skill levels, plus a power-level radar chart")

# ════════════════════════ 6. PROJECTS ════════════════════════
def tags_row(tags, x, y, maxw, size=10.5, col=SOFT, fill=DEEP, stroke=LINE):
    cx, cy, o = x, 0, ""
    for t in tags:
        w = len(t) * 6.6 + 20
        if cx + w > x + maxw:
            cx = x; cy += 27
        o += f'<rect x="{cx}" y="{y+cy}" width="{w:.0f}" height="21" rx="10.5" fill="{fill}" stroke="{stroke}"/><text x="{cx+w/2:.0f}" y="{y+cy+14.5}" font-size="{size}" fill="{col}" text-anchor="middle">{E(t)}</text>'
        cx += w + 8
    return o, cy + 21

def button(x, y, w=172, col=TEAL, label="VIEW REPO"):
    return (f'<polygon points="{para(x, y, w, 32, 10)}" fill="{DEEP if col == TEAL else ROSEDEEP}" stroke="{col}" stroke-opacity=".9"/>'
            f'<text x="{x+22}" y="{y+21}" font-size="12" font-weight="800" fill="{col}" letter-spacing="2.5">{label}</text>'
            f'<path d="M{x+w-12} {y+16} H{x+w+2} M{x+w-3} {y+11} L{x+w+2} {y+16} L{x+w-3} {y+21}" stroke="{col}" stroke-width="1.8"><animateTransform attributeName="transform" type="translate" values="0 0;4 0;0 0" dur="1.8s" repeatCount="indefinite"/></path>')

def project_featured():
    W, H = 1000, 384
    # right illustration: ranked candidates
    ill = ""
    lens = [250, 208, 168, 118]
    for i, ln in enumerate(lens):
        y = 70 + i * 56
        hot = i == 0
        ill += f'<circle cx="716" cy="{y+14}" r="15" fill="{DEEP}" stroke="{TEAL if not hot else ROSE}" stroke-width="{2 if hot else 1}"/>'
        ill += f'<circle cx="716" cy="{y+10}" r="4.5" fill="{TEAL if not hot else ROSE}" fill-opacity=".8"/><path d="M706 {y+24} q10 -11 20 0" fill="{TEAL if not hot else ROSE}" fill-opacity=".8"/>'
        ill += f'<text x="748" y="{y+8}" font-size="9" fill="{DIM}" letter-spacing="2">RANK {i+1:02d}</text>'
        ill += f'<rect x="748" y="{y+16}" width="236" height="9" rx="4.5" fill="{DEEP}"/>'
        ill += (f'<rect x="748" y="{y+16}" width="0" height="9" rx="4.5" fill="{ROSE if hot else TEAL}" fill-opacity="{1 if hot else .75}"><animate attributeName="width" values="0;{ln*.94:.0f};{ln*.94:.0f};0" keyTimes="0;.25;.85;1" dur="7s" begin="{i*.25}s" repeatCount="indefinite"/></rect>')
    ill += f'<text x="700" y="44" font-size="10.5" fill="{TEAL}" letter-spacing="3" font-weight="800">CANDIDATE RANKING</text>'
    title, tn = wrap("Recruitment Intelligence & Management System", 27, 52, 126, 38, 31, WHITE, 'font-weight="900"')
    desc, dn = wrap("An AI-powered recruitment ecosystem with candidate ranking, resume evaluation, role-based dashboards, and agentic AI evaluation workflows for modern enterprise hiring.", 56, 52, 126 + 38 * (tn - 1) + 34, 20, 13, BODY)
    ty = 126 + 38 * (tn - 1) + 34 + 20 * dn + 12
    tg, _ = tags_row(["React", "FastAPI", "PostgreSQL", "Docker", "Python", "Agentic AI"], 52, ty, 540)
    body = f"""
    <path d="{cut(.5,.5,999,H-1,30,0,30,0)}" fill="{PANEL}" stroke="{LINE}"/>
    <polygon points="640,1 999,1 999,{H-1} 600,{H-1}" fill="{DEEP}" fill-opacity=".55"/>
    <polygon points="640,1 999,1 999,{H-1} 600,{H-1}" fill="url(#ht)" mask="url(#fm)" opacity=".5"/>
    <line x1="640" y1="1" x2="600" y2="{H-1}" stroke="{TEAL}" stroke-opacity=".8" stroke-width="2"/>
    <line x1="650" y1="1" x2="610" y2="{H-1}" stroke="{ROSE}" stroke-opacity=".6" stroke-width="1"/>
    <path d="M.5 30 L30 .5 H130" stroke="{TEAL}" stroke-width="2.5"/>
    <polygon points="{para(52, 34, 238, 24, 8)}" fill="{ROSEDEEP}" stroke="{ROSE}" stroke-opacity=".8"/>
    <text x="175" y="51" font-size="10.5" fill="{ROSE}" text-anchor="middle" letter-spacing="3" font-weight="700">CH.01 · <tspan font-family="{JP}">主役</tspan> · FEATURED</text>
    <text x="52" y="94" font-size="10.5" fill="{TEAL}" letter-spacing="2.4">AGENTIC AI · FULL STACK · ENTERPRISE HIRING</text>
    {title}{desc}{tg}
    {button(52, H-62)}
    {ill}
    """
    extra = f"""<linearGradient id="fg" x1="1" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient><mask id="fm"><rect x="600" width="400" height="{H}" fill="url(#fg)"/></mask>"""
    svg("project-1.svg", W, H, body, "Recruitment Intelligence & Management System — featured project", extra)

def mini_card(fn, n, kanji, cat, title, desc, tags, ill, accent, cuts, titlew=24):
    W, H = 326, 524
    t, tn = wrap(title, titlew, 24, 212, 26, 19, WHITE, 'font-weight="900"')
    d, dn = wrap(desc, 38, 24, 212 + 26 * (tn - 1) + 30, 18.5, 12, BODY)
    ty = 212 + 26 * (tn - 1) + 30 + 18.5 * dn + 10
    tg, th = tags_row(tags, 24, ty, W - 48, 10, SOFT if accent == TEAL else ROSE, DEEP if accent == TEAL else ROSEDEEP, LINE if accent == TEAL else ROSE2)
    body = f"""
    <path d="{cut(.5,.5,W-1,H-1,*cuts)}" fill="{PANEL}" stroke="{LINE}"/>
    <clipPath id="ic"><polygon points="1,1 {W-1},1 {W-1},112 1,168"/></clipPath>
    <g clip-path="url(#ic)"><rect width="{W}" height="170" fill="{DEEP if accent == TEAL else ROSEDEEP}"/>
      <rect width="{W}" height="170" fill="url(#{'ht' if accent == TEAL else 'htr'})" mask="url(#im)" opacity=".7"/>{ill}</g>
    <polyline points="1,168 {W-1},112" stroke="{accent}" stroke-width="2"/>
    <text x="{W-16}" y="{H-14}" font-size="86" font-weight="900" font-family="{JP}" text-anchor="end" fill="none" stroke="{accent}" stroke-opacity=".10" stroke-width="1.2">{kanji}</text>
    <polygon points="{para(20, 14, 112, 22, 8)}" fill="{PANEL}" stroke="{accent}" stroke-opacity=".9"/>
    <text x="80" y="29" font-size="10" font-weight="800" fill="{accent}" text-anchor="middle" letter-spacing="2.5">CH.{n}</text>
    <text x="24" y="196" font-size="9.5" fill="{accent}" letter-spacing="2">{E(cat)}</text>
    {t}{d}{tg}
    {button(24, H-58, 160, accent)}
    """
    extra = f"""<linearGradient id="ig" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#000"/><stop offset="1" stop-color="#fff"/></linearGradient><mask id="im"><rect width="{W}" height="170" fill="url(#ig)"/></mask>"""
    svg(fn, W, H, body, f"{title} — project card", extra)

def project_minis():
    # 2: code assistant — code lines being typed + suggestion
    widths = [150, 90, 190, 120, 170, 70]
    cols = [TEAL, DIM, SOFT, DIM, TEAL, ROSE]
    ill = f'<rect x="30" y="20" width="266" height="88" rx="8" fill="{INK}" stroke="{LINE}"/>'
    ill += "".join(f'<circle cx="{44+i*12}" cy="34" r="3" fill="{c}" fill-opacity=".8"/>' for i, c in enumerate([ROSE, TEAL3, TEAL]))
    for i, (w, c) in enumerate(zip(widths, cols)):
        y = 46 + i * 10.5
        ill += (f'<rect x="{44 + (14 if i in (1,3,5) else 0)}" y="{y}" width="0" height="5" rx="2.5" fill="{c}" fill-opacity=".85">'
                f'<animate attributeName="width" values="0;{w};{w};0" keyTimes="0;.4;.9;1" dur="8s" begin="{i*.35:.2f}s" repeatCount="indefinite"/></rect>')
    ill += f'<rect x="196" y="84" width="76" height="22" rx="11" fill="{TEAL}" fill-opacity=".18" stroke="{TEAL}"/><text x="234" y="99" font-size="9.5" fill="{TEAL}" text-anchor="middle">explain()</text>'
    mini_card("project-2.svg", "02", "助", "LLM TOOLING · DEVELOPER PRODUCTIVITY", "AI Coding Assistant",
              "An intelligent developer-support platform combining LLMs, tool-assisted reasoning, and code analysis pipelines for contextual debugging, logic explanation, and AI-driven development workflows.",
              ["Python", "FastAPI", "LLM APIs", "Vector Search", "Prompt Engineering"], ill, TEAL, (0, 26, 0, 26))
    # 3: price chart rising + forecast
    pts = [(24, 128), (58, 118), (92, 124), (126, 98), (160, 104), (194, 78), (228, 84)]
    path = "M" + " L".join(f"{x},{y}" for x, y in pts)
    fc = f"M228,84 L262,60 L300,44"
    ill = "".join(f'<line x1="20" y1="{y}" x2="306" y2="{y}" stroke="{ROSE2}" stroke-opacity=".25"/>' for y in (40, 72, 104, 136))
    ill += f'<path d="{path} L228,150 L24,150 Z" fill="{ROSE}" fill-opacity=".10"/>'
    ill += f'<path d="{path}" stroke="{ROSE}" stroke-width="2.5" stroke-dasharray="400" stroke-dashoffset="400"><animate attributeName="stroke-dashoffset" values="400;0;0;400" keyTimes="0;.4;.9;1" dur="7s" repeatCount="indefinite"/></path>'
    ill += f'<path d="{fc}" stroke="{WHITE}" stroke-width="2" stroke-dasharray="5 5"><animate attributeName="stroke-opacity" values="0;0;1;1;0" keyTimes="0;.35;.5;.9;1" dur="7s" repeatCount="indefinite"/></path>'
    ill += f'<circle cx="300" cy="44" r="4" fill="{WHITE}" filter="url(#glow)"><animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;.4;.5;.9;1" dur="7s" repeatCount="indefinite"/></circle>'
    mini_card("project-3.svg", "03", "実", "MACHINE LEARNING · FORECASTING", "Agricultural Price Prediction System",
              "A machine learning forecasting platform predicting agricultural commodity prices using historical datasets, feature engineering, statistical modeling, and visualization for data-driven economic insights.",
              ["Python", "Pandas", "Scikit-Learn", "Matplotlib", "ML Pipeline"], ill, ROSE, (26, 0, 26, 0), 22)
    # 4: SHAP diverging bars
    vals = [62, 48, 34, -22, 16, -40]
    ill = f'<line x1="170" y1="12" x2="170" y2="128" stroke="{WHITE}" stroke-opacity=".5" stroke-dasharray="3 4"/>'
    for i, v in enumerate(vals):
        y = 22 + i * 17
        w = abs(v) * 1.9
        x = 170 if v > 0 else 170 - w
        c = TEAL if v > 0 else ROSE
        ill += f'<rect x="{170}" y="{y}" width="0" height="11" fill="{c}" fill-opacity=".85" transform="{"" if v > 0 else f"translate(0,0)"}"><animate attributeName="width" values="0;{w:.0f};{w:.0f};0" keyTimes="0;.3;.9;1" dur="7s" begin="{i*.2:.1f}s" repeatCount="indefinite"/>' + ("" if v > 0 else f'<animate attributeName="x" values="170;{x:.0f};{x:.0f};170" keyTimes="0;.3;.9;1" dur="7s" begin="{i*.2:.1f}s" repeatCount="indefinite"/>') + '</rect>'
    mini_card("project-4.svg", "04", "洪", "EXPLAINABLE AI · DISASTER PREPAREDNESS", "Flood Probability Prediction — XAI",
              "An interpretable ML system predicting flood risk from climatic and environmental data, replacing black-box models with SHAP-driven transparent predictions for disaster preparedness workflows.",
              ["Python", "Scikit-Learn", "SHAP", "Explainable AI", "Data Visualization"], ill, TEAL, (26, 0, 0, 26), 22)

# ════════════════════════ 7. CONNECT ════════════════════════
def connect():
    W, H = 1000, 250
    body = f"""
    <path d="{cut(.5,.5,999,H-1,0,40,0,40)}" fill="{PANEL}" stroke="{LINE}"/>
    <rect x="1" y="1" width="420" height="{H-2}" fill="url(#ht)" mask="url(#cmk)" opacity=".5"/>
    <g transform="translate(830,125)">
      {''.join(f'<circle r="{r}" stroke="{TEAL if i%2==0 else ROSE}" stroke-opacity="0"><animate attributeName="r" values="{r};{r+78}" dur="4.5s" begin="{i*1.1:.1f}s" repeatCount="indefinite"/><animate attributeName="stroke-opacity" values=".7;0" dur="4.5s" begin="{i*1.1:.1f}s" repeatCount="indefinite"/></circle>' for i, r in enumerate((10, 10, 10, 10)))}
      <circle r="9" fill="{TEAL}" filter="url(#softglow)"/>
      <circle r="38" stroke="{LINE}" stroke-dasharray="2 6"/><circle r="74" stroke="{LINE}" stroke-dasharray="2 8"/></g>
    <text x="52" y="52" font-size="11" fill="{ROSE}" letter-spacing="5">TRANSMISSION OPEN</text>
    <g transform="translate(52,118) skewX(-8)"><text font-size="46" font-weight="900" fill="{WHITE}">LET'S BUILD</text></g>
    <g transform="translate(52,174) skewX(-8)"><text font-size="46" font-weight="900" fill="{TEAL}" filter="url(#glow)">SOMETHING.</text></g>
    <text x="52" y="212" font-size="13" fill="{BODY}" font-family="{JP}">一緒に作ろう  ·  <tspan font-family="{FONT}">internships, collabs &amp; wild ideas welcome</tspan></text>
    <g clip-path="url(#pc)">{petals(6, W, H, 9, .6)}</g>
    """
    extra = f"""<clipPath id="pc"><path d="{cut(.5,.5,999,H-1,0,40,0,40)}"/></clipPath><linearGradient id="cg" x1="0" x2="1"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient><mask id="cmk"><rect width="420" height="{H}" fill="url(#cg)"/></mask>"""
    svg("connect.svg", W, H, body, "Let's build something — internships, collaborations and ideas welcome", extra)
    for i, label in enumerate(["GITHUB", "LINKEDIN", "LEETCODE", "EMAIL", "INSTAGRAM"]):
        c = TEAL if i % 2 == 0 else ROSE
        w, h = 186, 52
        b = (f'<polygon points="{para(1, 2, w-14, h-4, 12)}" fill="{DEEP if c == TEAL else ROSEDEEP}" stroke="{c}" stroke-opacity=".85">'
             f'<animate attributeName="stroke-opacity" values=".4;1;.4" dur="4s" begin="{i*.5}s" repeatCount="indefinite"/></polygon>'
             f'<text x="{w/2-3}" y="31" font-size="13" font-weight="800" fill="{WHITE}" text-anchor="middle" letter-spacing="3">{label}</text>'
             f'<polygon points="22,{h/2-4} 30,{h/2} 22,{h/2+4}" fill="{c}"/>')
        svg(f"btn-{label.lower()}.svg", w, h, b, f"{label} link")

# ════════════════════════ 8. FOOTER ════════════════════════
def footer():
    W, H = 1000, 260
    def ridge(base, amp, seed, col, op):
        rng = random.Random(seed); pts = [(0, base)]
        x = 0
        while x < W:
            x += rng.uniform(40, 110); pts.append((min(x, W), base - rng.uniform(0, amp)))
        d = "M0 " + str(H) + " L" + " L".join(f"{px:.0f} {py:.0f}" for px, py in pts) + f" L{W} {H} Z"
        return f'<path d="{d}" fill="{col}" fill-opacity="{op}"/>'
    body = f"""
    <rect width="{W}" height="{H}" fill="url(#sky)"/>
    <circle cx="500" cy="120" r="64" fill="{TEAL}" fill-opacity=".06" filter="url(#softglow)"/>
    <circle cx="500" cy="120" r="54" fill="url(#moon2)" stroke="{TEAL}" stroke-opacity=".7"/>
    <circle cx="486" cy="108" r="9" fill="{INK}" fill-opacity=".35"/><circle cx="515" cy="136" r="6" fill="{INK}" fill-opacity=".3"/><circle cx="520" cy="100" r="4" fill="{INK}" fill-opacity=".3"/>
    {petals(22, W, H, 21, .7)}
    {ridge(210, 70, 1, TEAL4, .35)}{ridge(228, 60, 2, DEEP, .9)}{ridge(244, 40, 3, INK, 1)}
    <text x="500" y="38" font-size="12" fill="{ROSE}" text-anchor="middle" letter-spacing="5" font-family="{JP}">生きている限り、可能性は無限</text>
    <text x="500" y="228" font-size="13" fill="{SOFT}" text-anchor="middle" font-style="italic">“No matter what anybody tells you, words and ideas can change the world.”</text>
    <text x="500" y="250" font-size="10.5" fill="{DIM}" text-anchor="middle" letter-spacing="3">MADE WITH CARE AND LOTS OF COFFEE — AASHIF SHADIN  <tspan fill="{ROSE}">∞</tspan></text>
    """
    extra = f"""<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{BG}"/><stop offset="1" stop-color="#0B1D1D"/></linearGradient>
    <radialGradient id="moon2" cx=".35" cy=".3" r=".9"><stop offset="0" stop-color="#1a4b47"/><stop offset="1" stop-color="{INK}"/></radialGradient>"""
    svg("footer.svg", W, H, body, "Footer — moonlit ridge with falling sakura petals", extra)

hero(); quote()
sechead("sec-about.svg", "01", "ABOUT", "自己", "who is behind the keyboard", right=False)
sechead("sec-projects.svg", "02", "PROJECTS", "作品", "featured work", right=True)
sechead("sec-arsenal.svg", "03", "ARSENAL", "武器", "tools of the trade", right=False)
sechead("sec-battle.svg", "04", "BATTLE LOG", "戦績", "numbers, streaks and signal", right=True)
sechead("sec-connect.svg", "05", "CONNECT", "連絡", "let's build something", right=False)
profile(); arsenal(); project_featured(); project_minis(); connect(); footer()
open(os.path.join(OUT, "battle-log.svg"), "w", encoding="utf-8").write(update_stats.render(None))  # placeholder until the Action runs
print("generated", len(os.listdir(OUT)), "files")
