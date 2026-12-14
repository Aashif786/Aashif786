#!/usr/bin/env python3
"""Generates the SVG components for Aashif's profile README (one dark-teal neon theme)."""
import html, textwrap, os, sys

OUT = sys.argv[1] if len(sys.argv) > 1 else "assets"
os.makedirs(OUT, exist_ok=True)

BG = "#0D1117"; PANEL = "#0B1418"; LINE = "#164040"; DEEP = "#0F2626"
TEAL = "#00C9A7"; TEAL2 = "#00A388"; TEAL3 = "#0A7A68"; TEAL4 = "#135A50"; TEAL5 = "#1B3F3B"
SOFT = "#88DDCC"; TEXT = "#CFEFE8"; BODY = "#8FB8B0"; DIM = "#5C7C7A"; WHITE = "#E6FFFA"
FONT = "'JetBrains Mono','SF Mono','Fira Code',Consolas,'DejaVu Sans Mono',monospace"
E = html.escape

DEFS = f"""
<filter id="glow" x="-30%" y="-30%" width="160%" height="160%">
  <feGaussianBlur stdDeviation="3.2" result="b"/>
  <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
</filter>
<filter id="softglow" x="-50%" y="-50%" width="200%" height="200%">
  <feGaussianBlur stdDeviation="6" result="b"/>
  <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
</filter>
<linearGradient id="fade" x1="0" x2="1" y1="0" y2="0">
  <stop offset="0" stop-color="{TEAL}" stop-opacity="0.9"/>
  <stop offset="0.55" stop-color="{TEAL}" stop-opacity="0.25"/>
  <stop offset="1" stop-color="{TEAL}" stop-opacity="0"/>
</linearGradient>
<linearGradient id="edge" x1="0" x2="1" y1="0" y2="0">
  <stop offset="0" stop-color="{TEAL}" stop-opacity="0"/>
  <stop offset="0.5" stop-color="{TEAL}" stop-opacity="0.85"/>
  <stop offset="1" stop-color="{TEAL}" stop-opacity="0"/>
</linearGradient>
"""

def svg(name, w, h, body, title, bg=True, extra_defs=""):
    bgrect = f'<rect width="{w}" height="{h}" fill="{BG}"/>' if bg else ""
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
         f'fill="none" role="img" aria-label="{E(title)}" font-family="{FONT}">'
         f'<title>{E(title)}</title><defs>{DEFS}{extra_defs}</defs>{bgrect}{body}</svg>')
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(s)

def lines(text, width, x, y, lh, size, fill, extra=""):
    out = []
    for i, ln in enumerate(textwrap.wrap(text, width)):
        out.append(f'<text x="{x}" y="{y + i*lh}" font-size="{size}" fill="{fill}" {extra}>{E(ln)}</text>')
    return "".join(out), len(textwrap.wrap(text, width))

# ───────────────────────── HEADER ─────────────────────────
def header():
    w, h = 1000, 320
    cx, cy = 800, 160
    orbit = f"""
    <g transform="translate({cx},{cy})">
      <circle r="118" stroke="{TEAL}" stroke-opacity="0.14" stroke-dasharray="2 7"/>
      <circle r="82"  stroke="{TEAL}" stroke-opacity="0.22"/>
      <circle r="46"  stroke="{TEAL}" stroke-opacity="0.32" stroke-dasharray="4 5"/>
      <g><animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="26s" repeatCount="indefinite"/>
         <circle cx="118" r="4" fill="{TEAL}" filter="url(#glow)"/><circle cx="-118" r="2.5" fill="{SOFT}" opacity="0.7"/></g>
      <g><animateTransform attributeName="transform" type="rotate" from="360" to="0" dur="17s" repeatCount="indefinite"/>
         <circle cx="82" r="5" fill="{TEAL}" filter="url(#glow)"/><circle cx="-82" r="3" fill="{TEAL3}"/></g>
      <g><animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="9s" repeatCount="indefinite"/>
         <circle cx="46" r="3.5" fill="{WHITE}" filter="url(#glow)"/></g>
      <circle r="9" fill="{TEAL}" filter="url(#softglow)"/>
      <circle r="9" stroke="{TEAL}" fill="none"><animate attributeName="r" values="9;30;9" dur="4s" repeatCount="indefinite"/>
        <animate attributeName="stroke-opacity" values="0.8;0;0.8" dur="4s" repeatCount="indefinite"/></circle>
    </g>"""
    body = f"""
    <rect width="{w}" height="{h}" fill="url(#hglow)"/>
    <rect width="{w}" height="{h}" fill="url(#grid)" mask="url(#gmask)"/>
    {orbit}
    <rect y="-6" width="{w}" height="3" fill="url(#scan)" opacity="0.5">
      <animate attributeName="y" from="-6" to="{h}" dur="7s" repeatCount="indefinite"/></rect>

    <g stroke="{TEAL}" stroke-opacity="0.55" stroke-width="1.5">
      <path d="M24 44 V24 H44"/><path d="M{w-44} 24 H{w-24} V44"/>
      <path d="M24 {h-44} V{h-24} H44"/><path d="M{w-44} {h-24} H{w-24} V{h-44}"/></g>

    <text x="64" y="86" font-size="14" fill="{DIM}">~/aashif <tspan fill="{TEAL}">$</tspan> whoami</text>
    <text x="62" y="168" font-size="66" font-weight="800" fill="{TEAL}" filter="url(#glow)" letter-spacing="2">AASHIF SHADIN</text>
    <text x="64" y="210" font-size="14" fill="{SOFT}" letter-spacing="2.6">AI ENGINEER  ·  FULL STACK DEVELOPER  ·  DATA SCIENTIST</text>
    <path d="M64 232 H500" stroke="url(#fade)" stroke-width="1.5"/>
    <clipPath id="type"><rect x="64" y="244" height="30" width="0">
      <animate attributeName="width" from="0" to="320" dur="2.2s" begin="0.6s" fill="freeze"/></rect></clipPath>
    <text x="64" y="266" font-size="18" fill="{WHITE}" clip-path="url(#type)"><tspan fill="{TEAL}">&gt;</tspan> Think. Build. Solve.</text>
    <rect x="262" y="250" width="9" height="19" fill="{TEAL}" opacity="0">
      <animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;0.01;0.5;0.51;1" dur="1.1s" begin="2.8s" repeatCount="indefinite"/></rect>
    <rect y="{h-2}" width="{w}" height="2" fill="url(#edge)"/>
    """
    extra = f"""
    <pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse">
      <path d="M40 0H0V40" stroke="#14403d" stroke-width="1" fill="none"/></pattern>
    <radialGradient id="gm" cx="0.78" cy="0.5" r="0.75"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#000"/></radialGradient>
    <mask id="gmask"><rect width="{w}" height="{h}" fill="url(#gm)"/></mask>
    <radialGradient id="hglow" cx="0.8" cy="0.5" r="0.6"><stop offset="0" stop-color="{TEAL}" stop-opacity="0.13"/><stop offset="1" stop-color="{TEAL}" stop-opacity="0"/></radialGradient>
    <linearGradient id="scan" x1="0" x2="1"><stop offset="0" stop-color="{TEAL}" stop-opacity="0"/><stop offset="0.5" stop-color="{TEAL}"/><stop offset="1" stop-color="{TEAL}" stop-opacity="0"/></linearGradient>
    """
    svg("header.svg", w, h, body, "Aashif Shadin — AI Engineer, Full Stack Developer, Data Scientist", extra_defs=extra)

# ───────────────────────── SECTION HEADS ─────────────────────────
def section(idx, name, comment):
    w, h = 1000, 70
    body = f"""
    <rect x="0.5" y="12.5" width="46" height="38" rx="5" fill="{DEEP}" stroke="{TEAL}" stroke-opacity="0.7"/>
    <text x="23.5" y="37" font-size="15" font-weight="700" fill="{TEAL}" text-anchor="middle">{idx}</text>
    <text x="66" y="29" font-size="21" font-weight="800" fill="{WHITE}" letter-spacing="5">{E(name)}</text>
    <text x="66" y="48" font-size="12" fill="{DIM}">// {E(comment)}</text>
    <path d="M0 64 H{w}" stroke="{LINE}" stroke-width="1"/>
    <path d="M0 64 H320" stroke="url(#fade)" stroke-width="2"/>
    <circle cy="64" r="3" fill="{TEAL}" filter="url(#glow)">
      <animate attributeName="cx" from="0" to="{w}" dur="6s" repeatCount="indefinite"/></circle>
    """
    svg(f"sec-{name.lower().replace(' ', '-')}.svg", w, h, body, f"{idx} {name}", bg=False)

# ───────────────────────── ABOUT (terminal + quote) ─────────────────────────
def about():
    w, h = 1000, 424
    rows = [
        ("name", "Aashif Shadin K N", 0),
        ("role", "AI Engineer & Full Stack Developer", 0),
        ("education", "B.Tech — Artificial Intelligence & Data Science", 0),
        ("location", "Coimbatore, Tamilnadu, India", 0),
        ("focus", "", 0),
        (None, "Intelligent Systems & Agentic AI", 1),
        (None, "Full Stack Web Engineering", 1),
        (None, "Machine Learning Pipelines", 1),
        (None, "Data Science & Predictive Analytics", 1),
        (None, "Scalable Backend Architecture", 1),
        ("motto", '"Think. Build. Solve."', 0),
        ("status", "Open to Internships & Collaborations", 0),
    ]
    y0, lh = 86, 27
    t = ""
    for i, (k, v, li) in enumerate(rows):
        y = y0 + i * lh
        if k is None:
            line = f'<tspan x="52" fill="{TEAL3}">-</tspan><tspan x="68" fill="{TEXT}">{E(v)}</tspan>'
        elif v == "":
            line = f'<tspan x="28" fill="{TEAL}">{k}</tspan><tspan fill="{DIM}">:</tspan>'
        else:
            vf = SOFT if k in ("motto", "status") else TEXT
            line = f'<tspan x="28" fill="{TEAL}">{k}</tspan><tspan fill="{DIM}">: </tspan><tspan fill="{vf}">{E(v)}</tspan>'
        t += (f'<text y="{y}" font-size="14" opacity="0">{line}'
              f'<animate attributeName="opacity" from="0" to="1" dur="0.35s" begin="{0.15 + i*0.22:.2f}s" fill="freeze"/></text>')
    # right quote panel
    quote = ("I build systems that think, from intelligent recruitment engines and explainable AI models "
             "to AI-powered developer tools and data-driven forecasting platforms. "
             "Engineering software that is not just functional but meaningful.")
    qt, qn = lines(quote, 38, 666, 112, 24, 14, TEXT, 'font-style="italic"')
    chips = [("OPEN TO INTERNSHIPS & COLLABS", True), ("COIMBATORE · INDIA", False), ("B.TECH · AI & DATA SCIENCE", False)]
    cy = 318
    ch = ""
    for j, (txt, live) in enumerate(chips):
        yy = cy + j * 36
        cw = len(txt) * 7.2 + 44
        ch += f'<rect x="644" y="{yy}" width="{cw:.0f}" height="26" rx="13" fill="{DEEP}" stroke="{TEAL if live else LINE}" stroke-opacity="{0.9 if live else 1}"/>'
        ch += f'<circle cx="662" cy="{yy+13}" r="3.5" fill="{TEAL if live else TEAL3}">'
        if live:
            ch += '<animate attributeName="opacity" values="1;0.25;1" dur="1.8s" repeatCount="indefinite"/>'
        ch += '</circle>'
        ch += f'<text x="676" y="{yy+17}" font-size="10.5" letter-spacing="1.2" fill="{SOFT if live else BODY}">{E(txt)}</text>'
    body = f"""
    <rect x="0.5" y="0.5" width="596" height="{h-1}" rx="12" fill="{PANEL}" stroke="{LINE}"/>
    <path d="M0.5 36 H596.5" stroke="{LINE}"/>
    <circle cx="24" cy="19" r="5" fill="{TEAL5}"/><circle cx="42" cy="19" r="5" fill="{TEAL5}"/><circle cx="60" cy="19" r="5" fill="{TEAL}" opacity="0.85"/>
    <text x="298" y="23" font-size="12" fill="{DIM}" text-anchor="middle">aashif@coimbatore: ~/profile.yml</text>
    {t}
    <rect x="28" y="{y0 + len(rows)*lh - 12}" width="9" height="17" fill="{TEAL}">
      <animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.5;0.51;1" dur="1.1s" repeatCount="indefinite"/></rect>

    <rect x="624.5" y="0.5" width="375" height="{h-1}" rx="12" fill="{PANEL}" stroke="{LINE}"/>
    <path d="M624.5 60 V30 Q624.5 0.5 654 0.5 H700" stroke="{TEAL}" stroke-width="2" stroke-opacity="0.9"/>
    <text x="646" y="82" font-size="70" font-weight="800" fill="{TEAL}" opacity="0.28" font-family="Georgia,serif">&#8220;</text>
    {qt}
    <path d="M646 {112 + qn*24 + 6} H940" stroke="url(#fade)"/>
    <text x="646" y="{cy - 12}" font-size="10.5" fill="{DIM}" letter-spacing="2">STATUS</text>
    {ch}
    """
    svg("about.svg", w, h, body, "About Aashif — profile card", bg=False)

# ───────────────────────── PHILOSOPHY ─────────────────────────
def philosophy():
    w, h = 1000, 200
    items = [("01", "THINK", "Frame the problem before the model. Understand the data, the user and the constraint."),
             ("02", "BUILD", "Ship clean, scalable systems: APIs, pipelines and interfaces that hold up in production."),
             ("03", "SOLVE", "Close the loop with explainable, measurable outcomes that people can actually trust.")]
    cw, gap = 320, 20
    b = ""
    for i, (n, t, d) in enumerate(items):
        x = i * (cw + gap)
        tx, _ = lines(d, 36, x + 26, 124, 21, 13, BODY)
        b += f"""
        <rect x="{x+0.5}" y="0.5" width="{cw-1}" height="{h-1}" rx="12" fill="{PANEL}" stroke="{LINE}"/>
        <path d="M{x+0.5} 40 V12 Q{x+0.5} 0.5 {x+12} 0.5 H{x+60}" stroke="{TEAL}" stroke-width="2"/>
        <text x="{x+cw-24}" y="74" font-size="58" font-weight="800" text-anchor="end" fill="none" stroke="{TEAL}" stroke-opacity="0.3" stroke-width="1.2">{n}</text>
        <text x="{x+26}" y="68" font-size="22" font-weight="800" letter-spacing="5" fill="{TEAL}" filter="url(#glow)">{t}</text>
        <path d="M{x+26} 88 H{x+90}" stroke="{TEAL}" stroke-width="2" stroke-opacity="0.8"/>
        {tx}
        """
        if i < 2:
            gx = x + cw + gap / 2
            b += (f'<path d="M{gx-4} {h/2-6} L{gx+3} {h/2} L{gx-4} {h/2+6}" stroke="{TEAL}" stroke-width="1.8">'
                  f'<animate attributeName="stroke-opacity" values="0.2;1;0.2" dur="2.4s" begin="{i*0.8}s" repeatCount="indefinite"/></path>')
    svg("philosophy.svg", w, h, b, "Philosophy: Think, Build, Solve", bg=False)

# ───────────────────────── PROJECT CARDS ─────────────────────────
PROJECTS = [
    ("01", "AGENTIC AI  ·  FULL STACK  ·  ENTERPRISE HIRING", "Recruitment Intelligence & Management System",
     ["React", "FastAPI", "PostgreSQL", "Docker", "Python", "Agentic AI"],
     "An AI-powered recruitment ecosystem with candidate ranking, resume evaluation, role-based dashboards, and agentic AI evaluation workflows for modern enterprise hiring.",
     "project-1.svg"),
    ("02", "LLM TOOLING  ·  DEVELOPER PRODUCTIVITY", "AI Coding Assistant",
     ["Python", "FastAPI", "LLM APIs", "Vector Search", "Prompt Engineering"],
     "An intelligent developer-support platform combining LLMs, tool-assisted reasoning, and code analysis pipelines for contextual debugging, logic explanation, and AI-driven development workflows.",
     "project-2.svg"),
    ("03", "MACHINE LEARNING  ·  FORECASTING", "Agricultural Price Prediction System",
     ["Python", "Pandas", "Scikit-Learn", "Matplotlib", "ML Pipeline"],
     "A machine learning forecasting platform predicting agricultural commodity prices using historical datasets, feature engineering, statistical modeling, and visualization for data-driven economic insights.",
     "project-3.svg"),
    ("04", "EXPLAINABLE AI  ·  DISASTER PREPAREDNESS", "Flood Probability Prediction — XAI",
     ["Python", "Scikit-Learn", "SHAP", "Explainable AI", "Data Visualization"],
     "An interpretable ML system predicting flood risk from climatic and environmental data, replacing black-box models with SHAP-driven transparent predictions for disaster preparedness workflows.",
     "project-4.svg"),
]

def project_cards():
    w, h = 490, 356
    for n, cat, title, tags, desc, fn in PROJECTS:
        tt, tn = lines(title, 36, 28, 88, 25, 19, WHITE, 'font-weight="700"')
        ty = 88 + 25 * 2 + 4
        dt, dn = lines(desc, 56, 28, ty + 14, 19, 12, BODY)
        # tags (wrap into rows)
        x, y, tg = 28, 0, []
        rows_y = h - 118
        for tag in tags:
            cw_ = len(tag) * 6.6 + 20
            if x + cw_ > w - 28:
                x = 28; y += 27
            tg.append((x, y, cw_, tag)); x += cw_ + 8
        tags_svg = "".join(
            f'<rect x="{a}" y="{rows_y + b}" width="{c:.0f}" height="21" rx="10.5" fill="{DEEP}" stroke="{LINE}"/>'
            f'<text x="{a + c/2:.0f}" y="{rows_y + b + 14.5}" font-size="10.5" fill="{SOFT}" text-anchor="middle">{E(t)}</text>'
            for a, b, c, t in tg)
        body = f"""
        <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="14" fill="{PANEL}" stroke="{LINE}"/>
        <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="14" stroke="{TEAL}" stroke-opacity="0.0">
          <animate attributeName="stroke-opacity" values="0;0.55;0" dur="5s" begin="{int(n)*0.7}s" repeatCount="indefinite"/></rect>
        <path d="M0.5 46 V14 Q0.5 0.5 14 0.5 H80" stroke="{TEAL}" stroke-width="2"/>
        <path d="M{w-0.5} {h-46} V{h-14} Q{w-0.5} {h-0.5} {w-14} {h-0.5} H{w-80}" stroke="{TEAL}" stroke-width="2" stroke-opacity="0.6"/>
        <text x="{w-24}" y="76" font-size="62" font-weight="800" text-anchor="end" stroke="{TEAL}" stroke-opacity="0.22" stroke-width="1.2" fill="none">{n}</text>
        <text x="28" y="44" font-size="10.5" fill="{TEAL}" letter-spacing="1.6">{E(cat)}</text>
        {tt}
        {dt}
        {tags_svg}
        <rect x="28" y="{h-56}" width="172" height="32" rx="8" fill="{DEEP}" stroke="{TEAL}" stroke-opacity="0.8"/>
        <text x="46" y="{h-35}" font-size="12" font-weight="700" fill="{TEAL}" letter-spacing="2">VIEW REPO</text>
        <path d="M168 {h-40} H182 M177 {h-45} L182 {h-40} L177 {h-35}" stroke="{TEAL}" stroke-width="1.8">
          <animateTransform attributeName="transform" type="translate" values="0 0;4 0;0 0" dur="1.8s" repeatCount="indefinite"/></path>
        """
        svg(fn, w, h, body, f"{title} — project card", bg=False)

# ───────────────────────── PIPELINE ─────────────────────────
def pipeline():
    w, h = 1000, 200
    nodes = [("RAW", "DATA", "ingest · clean"), ("FEATURE", "ENGINEERING", "signal · encode"),
             ("MODEL", "OR AGENT", "train · reason · act"), ("EXPLAIN-", "ABILITY", "SHAP · trust"),
             ("FASTAPI", "SERVICE", "serve · validate"), ("REACT", "INTERFACE", "explore · interact"),
             ("DECISION", "", "act with confidence")]
    nw, gap, y, nh = 116, 28, 44, 76
    x0 = (w - (7 * nw + 6 * gap)) / 2
    path = f"M{x0 + nw/2} {y + nh/2} H{x0 + 6*(nw+gap) + nw/2}"
    b = f'<path d="{path}" stroke="{LINE}" stroke-width="2"/>'
    b += (f'<path d="{path}" stroke="{TEAL}" stroke-width="2" stroke-dasharray="6 10" stroke-opacity="0.8">'
          f'<animate attributeName="stroke-dashoffset" from="32" to="0" dur="1.6s" repeatCount="indefinite"/></path>')
    for i, (l1, l2, cap) in enumerate(nodes):
        x = x0 + i * (nw + gap)
        last = i == 6
        fill = DEEP if not last else TEAL
        stroke = TEAL if last or i in (2, 3) else TEAL3
        tc = BG if last else WHITE
        b += f'<rect x="{x:.1f}" y="{y}" width="{nw}" height="{nh}" rx="12" fill="{PANEL if not last else TEAL}" stroke="{stroke}" stroke-opacity="0.9"'
        b += f' filter="url(#softglow)"' if last else ''
        b += '/>'
        b += f'<text x="{x+10:.1f}" y="{y+18}" font-size="9.5" fill="{BG if last else DIM}" letter-spacing="1">0{i+1}</text>'
        if l2:
            b += f'<text x="{x+nw/2:.1f}" y="{y+43}" font-size="12" font-weight="700" fill="{tc}" text-anchor="middle" letter-spacing="1">{E(l1)}</text>'
            b += f'<text x="{x+nw/2:.1f}" y="{y+60}" font-size="12" font-weight="700" fill="{tc}" text-anchor="middle" letter-spacing="1">{E(l2)}</text>'
        else:
            b += f'<text x="{x+nw/2:.1f}" y="{y+50}" font-size="13" font-weight="800" fill="{tc}" text-anchor="middle" letter-spacing="2">{E(l1)}</text>'
        b += f'<text x="{x+nw/2:.1f}" y="{y+nh+26}" font-size="10.5" fill="{BODY}" text-anchor="middle">{E(cap)}</text>'
    b += (f'<circle r="5" fill="{WHITE}" filter="url(#glow)"><animateMotion dur="5.5s" repeatCount="indefinite" path="{path}"/></circle>')
    svg("pipeline.svg", w, h, b, "How I build: raw data to decision pipeline", bg=False)

# ───────────────────────── STACK ─────────────────────────
STACK = [
    ("LANGUAGES", [("Python", 5), ("Java", 4), ("SQL", 4), ("JavaScript", 3), ("C / C++", 2)]),
    ("FULL STACK", [("FastAPI", 4), ("React", 3), ("Docker", 3), ("Node.js", 2)]),
    ("AI / ML", [("Scikit-Learn", 4), ("OpenAI API", 4), ("TensorFlow", 3), ("LangChain", 3), ("SHAP / XAI", 3), ("PyTorch", 2)]),
    ("DATA SCIENCE", [("Pandas", 5), ("Jupyter", 5), ("NumPy", 4), ("Matplotlib", 4), ("Seaborn", 3)]),
    ("DATABASES", [("PostgreSQL", 4), ("MySQL", 3), ("Redis / Vector DB", 1)]),
    ("TOOLS", [("Git", 5), ("GitHub", 5), ("VS Code", 5), ("Linux", 3), ("Postman", 3)]),
]
LEVEL_FILL = {5: TEAL, 4: TEAL2, 3: TEAL3, 2: TEAL4, 1: TEAL5}
LEVEL_NAME = {5: "Expert", 4: "Advanced", 3: "Proficient", 2: "Intermediate", 1: "Familiar"}

def stack():
    w = 1000
    area_x, area_w = 200, 800
    y = 24
    b = ""
    blocks = []
    for cat, items in STACK:
        x, ry, placed = 0, 0, []
        for name, lv in items:
            cw_ = 16 + len(name) * 7.4 + 14 + 37 + 14
            if x + cw_ > area_w:
                x = 0; ry += 42
            placed.append((x, ry, cw_, name, lv)); x += cw_ + 10
        blocks.append((cat, placed, ry + 34))
    for bi, (cat, placed, bh) in enumerate(blocks):
        b += f'<text x="28" y="{y + 21}" font-size="12" font-weight="700" fill="{TEAL}" letter-spacing="3">{cat}</text>'
        b += f'<text x="28" y="{y + 38}" font-size="10" fill="{DIM}">{len(placed):02d} tools</text>'
        for x, ry, cw_, name, lv in placed:
            cx_, cy_ = area_x + x, y + ry
            hot = lv >= 4
            b += (f'<rect x="{cx_+0.5:.1f}" y="{cy_+0.5:.1f}" width="{cw_:.0f}" height="32" rx="8" fill="{DEEP if hot else PANEL}" '
                  f'stroke="{LEVEL_FILL[lv]}" stroke-opacity="{0.95 if hot else 0.8}"/>')
            b += f'<text x="{cx_ + 14}" y="{cy_ + 20.5}" font-size="12.5" fill="{WHITE if hot else TEXT}">{E(name)}</text>'
            px = cx_ + cw_ - 14 - 37
            for k in range(5):
                on = k < lv
                b += f'<rect x="{px + k*8:.0f}" y="{cy_ + 13}" width="5" height="7" rx="1.5" fill="{LEVEL_FILL[lv] if on else TEAL5}" opacity="{1 if on else 0.55}"/>'
        y += bh + 14
        b += f'<path d="M28 {y - 7} H{w-28}" stroke="{LINE}" stroke-opacity="0.7"/>'
        y += 8
    # legend
    lx = 28
    for lv in (5, 4, 3, 2, 1):
        b += f'<rect x="{lx}" y="{y+8}" width="12" height="8" rx="2" fill="{LEVEL_FILL[lv]}"/>'
        b += f'<text x="{lx+18}" y="{y+16}" font-size="10.5" fill="{BODY}">{LEVEL_NAME[lv]}</text>'
        lx += 18 + len(LEVEL_NAME[lv]) * 6.6 + 26
    b += f'<text x="{w-28}" y="{y+16}" font-size="10.5" fill="{DIM}" text-anchor="end">brighter teal = deeper confidence</text>'
    h = y + 36
    frame = f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="14" fill="{PANEL}" stroke="{LINE}"/>'
    frame += f'<path d="M0.5 44 V14 Q0.5 0.5 14 0.5 H90" stroke="{TEAL}" stroke-width="2"/>'
    svg("stack.svg", w, h, frame + b, "Tech stack with confidence levels", bg=False)

# ───────────────────────── SPOKEN LANGUAGES ─────────────────────────
def spoken():
    w = 1000
    data = [("Tamil", "South India", 100, "NATIVE"), ("English", "Global", 83, "PROFESSIONAL"),
            ("Hindi", "North India", 58, "BASIC"), ("Urdu", "South Asia", 50, "BASIC"), ("Malayalam", "Kerala", 42, "BASIC")]
    rh = 40; h = 36 + len(data) * rh
    b = f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="14" fill="{PANEL}" stroke="{LINE}"/>'
    b += f'<path d="M0.5 44 V14 Q0.5 0.5 14 0.5 H90" stroke="{TEAL}" stroke-width="2"/>'
    bx, bw = 300, 480
    for i, (n, r, p, lv) in enumerate(data):
        y = 34 + i * rh
        b += f'<text x="32" y="{y+8}" font-size="15" font-weight="700" fill="{WHITE}">{n}</text>'
        b += f'<text x="150" y="{y+8}" font-size="11" fill="{DIM}">{r}</text>'
        b += f'<rect x="{bx}" y="{y}" width="{bw}" height="8" rx="4" fill="{DEEP}"/>'
        fillc = TEAL if p == 100 else (TEAL2 if p > 70 else TEAL4)
        b += (f'<rect x="{bx}" y="{y}" width="0" height="8" rx="4" fill="{fillc}">'
              f'<animate attributeName="width" from="0" to="{bw*p/100:.0f}" dur="1.3s" begin="{0.2+i*0.18:.2f}s" fill="freeze"/></rect>')
        b += f'<text x="{w-32}" y="{y+8}" font-size="11" fill="{SOFT}" text-anchor="end" letter-spacing="2">{lv}</text>'
    svg("spoken.svg", w, h, b, "Spoken languages", bg=False)

# ───────────────────────── CONNECT BUTTONS ─────────────────────────
def connect():
    for label in ["GITHUB", "LINKEDIN", "LEETCODE", "EMAIL", "INSTAGRAM"]:
        w, h = 184, 52
        b = f"""
        <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="10" fill="{PANEL}" stroke="{TEAL}" stroke-opacity="0.55">
          <animate attributeName="stroke-opacity" values="0.35;0.9;0.35" dur="4s" repeatCount="indefinite"/></rect>
        <circle cx="26" cy="26" r="3.5" fill="{TEAL}" filter="url(#glow)"/>
        <text x="44" y="31" font-size="13" font-weight="700" fill="{WHITE}" letter-spacing="3">{label}</text>
        <path d="M{w-34} 32 L{w-22} 20 M{w-31} 20 H{w-22} V29" stroke="{TEAL}" stroke-width="1.8"/>
        """
        svg(f"btn-{label.lower()}.svg", w, h, b, f"{label} link", bg=False)

# ───────────────────────── FOOTER ─────────────────────────
def footer():
    w, h = 1000, 230
    def wave(amp, per, ph, op, y, dur):
        pts = ""
        for xx in range(-per, w + per * 2 + 1, 10):
            import math
            yy = y + amp * math.sin((xx + ph) * 2 * math.pi / per)
            pts += f'{"M" if pts == "" else "L"}{xx} {yy:.1f} '
        pts += f"L{w + per*2} {h} L{-per} {h} Z"
        return (f'<path d="{pts}" fill="{TEAL}" fill-opacity="{op}"><animateTransform attributeName="transform" type="translate" '
                f'from="0 0" to="{-per} 0" dur="{dur}s" repeatCount="indefinite"/></path>')
    b = wave(10, 400, 0, 0.05, 184, 14) + wave(8, 250, 90, 0.07, 194, 9) + wave(6, 160, 30, 0.10, 205, 6)
    b += f'<path d="M0 0 H{w}" stroke="url(#edge)" stroke-width="2"/>'
    b += f'<text x="{w/2}" y="64" font-size="17" font-style="italic" fill="{SOFT}" text-anchor="middle">&#8220;No matter what anybody tells you, words and ideas can change the world.&#8221;</text>'
    b += f'<text x="{w/2}" y="108" font-size="15" font-weight="700" fill="{TEAL}" text-anchor="middle" letter-spacing="5" filter="url(#glow)">KEEP BUILDING.  KEEP LEARNING.</text>'
    b += f'<text x="{w/2}" y="140" font-size="12" fill="{DIM}" text-anchor="middle">Made with care and lots of coffee — Aashif Shadin</text>'
    svg("footer.svg", w, h, b, "Footer", bg=False)

header()
for i, (n, t, c) in enumerate([("01", "ABOUT", "who is behind the keyboard"), ("02", "PHILOSOPHY", "think → build → solve"),
                               ("03", "PROJECTS", "featured work"), ("04", "PIPELINE", "from raw data to a decision"),
                               ("05", "STACK", "tools of the trade"), ("06", "ANALYTICS", "numbers, streaks and signal"),
                               ("07", "LANGUAGES", "spoken, not compiled"), ("08", "CONNECT", "let's build something")]):
    section(n, t, c)
about(); philosophy(); project_cards(); pipeline(); stack(); spoken(); connect(); footer()
print("generated", len(os.listdir(OUT)), "files")
