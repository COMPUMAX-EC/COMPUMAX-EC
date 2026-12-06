"""Build the SVG cards of the COMPUMAX-EC profile README from live GitHub data.

Run:  GITHUB_TOKEN=... python scripts/generate.py
Needs Pillow (for the ASCII logo). Every card is written to the repo root.
"""

from __future__ import annotations

import datetime as dt
import io
import json
import math
import os
import urllib.request
from collections import Counter, defaultdict
from html import escape
from pathlib import Path

from PIL import Image

LOGIN = "COMPUMAX-EC"
# Organisations that are the user's own work, so their PRs are not "upstream".
OWN_OWNERS = {"COMPUMAX-EC", "Computacion-UPEC", "Leoslanda"}
OUT = Path(__file__).resolve().parent.parent

HOME = ("Quito", -0.18, -78.47)
# Where upstream projects are based. Owners missing here stay off the globe.
OWNER_PLACES = {
    "unit8co": ("darts · Lausanne", 46.52, 6.63),
    "SigmaHQ": ("Sigma · Germany", 51.0, 10.0),
}
EXTRA_PLACES: list[tuple[str, float, float]] = []

STACK = [
    "Python", "FastAPI", "PostgreSQL", "Next.js", "TypeScript", "React", "Docker",
    "GitHub Actions", "Apache Fineract", "Java", "Modbus", "darts", "pandas",
    "Django", "Supabase", "Vercel", "Playwright", "Tailwind", "Remotion", "PHP",
    "Kotlin", "Sigma", "uv", "Linux",
]

BG = "#0D1117"
PANEL = "#111826"
LINE = "#1F2A3C"
CYAN = "#00F0FF"
GREEN = "#00E599"
TEXT = "#A9B1D6"
MUTED = "#5C6A85"
FONT = "JetBrains Mono, Fira Code, Consolas, monospace"


# ---------------------------------------------------------------- data ----
def gql(query: str, **variables) -> dict:
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Authorization": f"bearer {token}", "User-Agent": "profile-cards"},
    )
    with urllib.request.urlopen(req, timeout=60) as r:
        body = json.load(r)
    if body.get("errors"):
        raise RuntimeError(body["errors"])
    return body["data"]


def fetch() -> dict:
    user = gql(
        """query($login:String!){user(login:$login){
          login name createdAt avatarUrl(size:200) followers{totalCount}
          repositories(ownerAffiliations:OWNER,privacy:PUBLIC,first:100,isFork:false){
            totalCount nodes{stargazerCount primaryLanguage{name}}}
          contributionsCollection{contributionCalendar{totalContributions
            weeks{contributionDays{date contributionCount weekday}}}}}}""",
        login=LOGIN,
    )["user"]
    prs, cursor = [], None
    query = f"is:pr author:{LOGIN} " + " ".join(f"-user:{o}" for o in OWN_OWNERS)
    while True:
        page = gql(
            """query($q:String!,$after:String){search(query:$q,type:ISSUE,first:100,after:$after){
              pageInfo{hasNextPage endCursor}
              nodes{... on PullRequest{title number url state createdAt mergedAt
                repository{nameWithOwner owner{login}}}}}}""",
            q=query, after=cursor,
        )["search"]
        prs += [n for n in page["nodes"] if n]
        if not page["pageInfo"]["hasNextPage"]:
            break
        cursor = page["pageInfo"]["endCursor"]
    user["prs"] = prs
    return user


# --------------------------------------------------------------- utils ----
def svg(w: int, h: int, body: str, style: str = "") -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" font-family="{FONT}">'
        f"<style>{style}</style>"
        f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="12" fill="{BG}" stroke="{LINE}"/>'
        f"{body}</svg>\n"
    )


def write(name: str, content: str) -> None:
    (OUT / name).write_text(content, encoding="utf-8")
    print(f"wrote {name} ({len(content)//1024} KB)")


def fade_frames(n: int, dur: float) -> str:
    """CSS that shows frame i of n for dur/n seconds, looping."""
    pct = 100 / n
    css = (
        f".fr{{opacity:0;animation:fr {dur}s linear infinite}}"
        f"@keyframes fr{{0%,{pct:.3f}%{{opacity:1}}{pct+0.001:.3f}%,100%{{opacity:0}}}}"
    )
    css += "".join(f".f{i}{{animation-delay:{i*dur/n - dur:.3f}s}}" for i in range(n))
    return css


# -------------------------------------------------------------- header ----
def header(u: dict) -> str:
    w, h = 860, 210
    lines = [
        "Computer Engineer · Applied AI",
        "Fintech — AI for credit unions & banks",
        "GADs — data & AI for local governments",
        "Energy — predictive maintenance & Modbus",
    ]
    n, dur = len(lines), 12
    style = (
        f".t{{opacity:0;animation:t {dur}s infinite}}"
        f"@keyframes t{{0%{{opacity:0}}3%,22%{{opacity:1}}25%,100%{{opacity:0}}}}"
        + "".join(f".t{i}{{animation-delay:{i*dur/n}s}}" for i in range(n))
        + "@keyframes scan{from{transform:translateY(-20px)}to{transform:translateY(230px)}}"
        ".scan{animation:scan 5s linear infinite}"
        "@keyframes blink{50%{opacity:0}}.cur{animation:blink 1s steps(1) infinite}"
    )
    grid = "".join(
        f'<line x1="{x}" y1="0" x2="{x}" y2="{h}" stroke="{LINE}" stroke-width=".6"/>'
        for x in range(0, w, 28)
    ) + "".join(
        f'<line x1="0" y1="{y}" x2="{w}" y2="{y}" stroke="{LINE}" stroke-width=".6"/>'
        for y in range(0, h, 28)
    )
    typed = "".join(
        f'<text class="t t{i}" x="430" y="132" text-anchor="middle" font-size="20" '
        f'fill="{CYAN}">{escape(s)}<tspan class="cur" fill="{GREEN}">▌</tspan></text>'
        for i, s in enumerate(lines)
    )
    body = (
        f'<defs><linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="{CYAN}"/>'
        f'<stop offset="1" stop-color="{GREEN}"/></linearGradient>'
        f'<linearGradient id="s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{CYAN}" stop-opacity="0"/>'
        f'<stop offset="1" stop-color="{CYAN}" stop-opacity=".18"/></linearGradient>'
        f'<clipPath id="c"><rect width="{w}" height="{h}" rx="12"/></clipPath></defs>'
        f'<g clip-path="url(#c)">{grid}<rect class="scan" x="0" y="0" width="{w}" height="24" fill="url(#s)"/></g>'
        f'<text x="430" y="86" text-anchor="middle" font-size="44" font-weight="700" fill="url(#g)">'
        f"Geovanny Basantes</text>{typed}"
        f'<text x="430" y="180" text-anchor="middle" font-size="13" fill="{MUTED}">'
        f"Quito, Ecuador · @{LOGIN} · Fintech · GADs · Energy</text>"
    )
    return svg(w, h, body, style)


# ---------------------------------------------------------- ascii logo ----
def ascii_logo(u: dict) -> str:
    w, h = 370, 380
    with urllib.request.urlopen(u["avatarUrl"], timeout=60) as r:
        img = Image.open(io.BytesIO(r.read())).convert("L")
    cols, fs = 64, 9
    cw = fs * 0.6
    rows = int(cols * cw / fs)  # keep the image square on screen
    img = img.resize((cols, rows))
    ramp = " .:-=+*#%@"
    px = img.load()
    out = []
    for y in range(rows):
        line = ""
        for x in range(cols):
            # keep only the round badge; its light shapes become dense characters
            dx, dy = x / cols - 0.5, (y / rows - 0.47) * 1.0
            inside = dx * dx + dy * dy < 0.36 ** 2
            v = max(0.0, min(0.999, (px[x, y] - 90) / 150))  # blue fades out, white stays
            line += ramp[int(v * len(ramp))] if inside else " "
        out.append(line)
    x0 = (w - cols * cw) / 2
    y0 = (h - rows * fs) / 2 + fs
    text = "".join(
        f'<tspan x="{x0:.1f}" y="{y0 + i*fs:.1f}">{escape(line)}</tspan>'
        for i, line in enumerate(out)
    )
    body = (
        f'<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{CYAN}"/>'
        f'<stop offset="1" stop-color="{GREEN}"/></linearGradient></defs>'
        f'<text font-size="{fs}" fill="url(#g)" xml:space="preserve">{text}</text>'
    )
    return svg(w, h, body)


# ----------------------------------------------------------- info card ----
def info_card(u: dict) -> str:
    w, h = 490, 380
    repos = u["repositories"]
    stars = sum(n["stargazerCount"] for n in repos["nodes"])
    langs = Counter(n["primaryLanguage"]["name"] for n in repos["nodes"] if n["primaryLanguage"])
    merged = sum(1 for p in u["prs"] if p["state"] == "MERGED")
    opened = sum(1 for p in u["prs"] if p["state"] == "OPEN")
    upstream = len({p["repository"]["nameWithOwner"] for p in u["prs"]})
    since = u["createdAt"][:4]
    years = dt.date.today().year - int(since)
    rows = [
        ("OS", "Ecuador · Quito"),
        ("Host", "Compumax · DevIALabs"),
        ("Role", "Computer Engineer"),
        ("Focus", "Applied AI: Fintech · GADs · Energy"),
        ("Stack", "Python · FastAPI · PostgreSQL"),
        ("", "Next.js · Docker · Fineract · Modbus"),
        ("Langs", " · ".join(l for l, _ in langs.most_common(4))),
        ("Repos", f"{repos['totalCount']} public · {stars} stars"),
        ("Commits", f"{u['contributionsCollection']['contributionCalendar']['totalContributions']} contributions, last year"),
        ("Upstream", f"{merged} merged · {opened} open PRs in {upstream} projects"),
        ("Uptime", f"on GitHub since {since} ({years} years)"),
    ]
    y = 48
    title = f'{LOGIN.lower()}@github'
    body = (
        f'<text x="24" y="{y}" font-size="15" font-weight="700"><tspan fill="{CYAN}">{title}</tspan></text>'
        f'<text x="24" y="{y+16}" font-size="13" fill="{MUTED}">{"─"*len(title)}</text>'
    )
    y += 44
    for k, v in rows:
        body += (
            f'<text x="24" y="{y}" font-size="13.5"><tspan fill="{GREEN}" font-weight="700">{escape(k)}</tspan>'
            f'<tspan x="120" fill="{TEXT}">{escape(v)}</tspan></text>'
        )
        y += 24
    palette = ["#1F2A3C", "#ff5f56", "#ffbd2e", GREEN, CYAN, "#7aa2f7", "#bb9af7", TEXT]
    body += "".join(
        f'<rect x="{24 + i*26}" y="{h-40}" width="22" height="14" rx="2" fill="{c}"/>'
        for i, c in enumerate(palette)
    )
    return svg(w, h, body)


# --------------------------------------------------------------- globe ----
def ortho(lat, lon, lon0, lat0, r, cx, cy):
    la, lo = math.radians(lat), math.radians(lon - lon0)
    p0 = math.radians(lat0)
    x = r * math.cos(la) * math.sin(lo)
    y = -r * (math.cos(p0) * math.sin(la) - math.sin(p0) * math.cos(la) * math.cos(lo))
    vis = math.sin(p0) * math.sin(la) + math.cos(p0) * math.cos(la) * math.cos(lo)
    return cx + x, cy + y, vis


def to_vec(lat, lon):
    la, lo = math.radians(lat), math.radians(lon)
    return (math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la))


def arc_points(a, b, steps=40):
    va, vb = to_vec(*a), to_vec(*b)
    om = math.acos(max(-1, min(1, sum(i * j for i, j in zip(va, vb)))))
    pts = []
    for s in range(steps + 1):
        t = s / steps
        k1 = math.sin((1 - t) * om) / math.sin(om)
        k2 = math.sin(t * om) / math.sin(om)
        v = [k1 * i + k2 * j for i, j in zip(va, vb)]
        lat = math.degrees(math.asin(v[2]))
        lon = math.degrees(math.atan2(v[1], v[0]))
        lift = 1 + 0.18 * math.sin(math.pi * t) * min(1, om / 1.2)
        pts.append((lat, lon, lift))
    return pts


def path(pts):
    return "M" + "L".join(f"{x:.1f},{y:.1f}" for x, y in pts)


def visible_runs(points):
    runs, cur = [], []
    for x, y, vis in points:
        if vis > 0:
            cur.append((x, y))
        elif cur:
            runs.append(cur)
            cur = []
    if cur:
        runs.append(cur)
    return [r for r in runs if len(r) > 1]


def globe(u: dict) -> str:
    w, h, r, cx, cy, tilt = 430, 400, 150, 215, 190, 12
    owners = {p["repository"]["owner"]["login"] for p in u["prs"]}
    places = [OWNER_PLACES[o] for o in sorted(owners) if o in OWNER_PLACES] + EXTRA_PLACES
    n, dur = 24, 24
    frames = []
    for i in range(n):
        lon0 = HOME[2] + 70 - i * 360 / n
        g = []
        for lon in range(-180, 180, 20):
            pts = [ortho(lat, lon, lon0, tilt, r, cx, cy) for lat in range(-90, 91, 9)]
            g += [f'<path d="{path(run)}"/>' for run in visible_runs(pts)]
        for lat in range(-60, 61, 20):
            pts = [ortho(lat, lon, lon0, tilt, r, cx, cy) for lon in range(-180, 181, 9)]
            g += [f'<path d="{path(run)}"/>' for run in visible_runs(pts)]
        grid = f'<g fill="none" stroke="{LINE}" stroke-width="1">{"".join(g)}</g>'
        arcs, dots = [], []
        for k, (name, lat, lon) in enumerate(places):
            pts = []
            for la, lo, lift in arc_points(HOME[1:], (lat, lon)):
                x, y, vis = ortho(la, lo, lon0, tilt, r * lift, cx, cy)
                # a lifted point outside the disc is in front of the horizon
                outside = math.hypot(x - cx, y - cy) > r
                pts.append((x, y, 1 if outside else vis))
            arcs += [f'<path d="{path(run)}"/>' for run in visible_runs(pts)]
            x, y, vis = ortho(lat, lon, lon0, tilt, r, cx, cy)
            if vis > 0:
                dots.append(
                    f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.5" fill="{GREEN}"/>'
                    f'<text x="{x+7:.1f}" y="{y-6+16*(k%2):.1f}" font-size="11" fill="{TEXT}">{escape(name)}</text>'
                )
        x, y, vis = ortho(HOME[1], HOME[2], lon0, tilt, r, cx, cy)
        if vis > 0:
            dots.append(
                f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="{CYAN}"/>'
                f'<text x="{x+8:.1f}" y="{y+14:.1f}" font-size="11" font-weight="700" fill="{CYAN}">Quito</text>'
            )
        frames.append(
            f'<g class="fr f{i}">{grid}<g fill="none" stroke="{CYAN}" stroke-width="1.6" '
            f'stroke-opacity=".85">{"".join(arcs)}</g>{"".join(dots)}</g>'
        )
    body = (
        f'<defs><radialGradient id="o" cx=".38" cy=".35" r=".75"><stop offset="0" stop-color="#132033"/>'
        f'<stop offset="1" stop-color="{BG}"/></radialGradient></defs>'
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#o)" stroke="{CYAN}" stroke-opacity=".35"/>'
        + "".join(frames)
        + f'<text x="{w/2}" y="{h-18}" text-anchor="middle" font-size="12" fill="{MUTED}">'
        f"From Quito to the projects I contribute to</text>"
    )
    return svg(w, h, body, fade_frames(n, dur))


# --------------------------------------------------------- tech sphere ----
def tech_sphere(u: dict) -> str:
    w, h, r, cx, cy, tilt = 430, 400, 140, 215, 190, math.radians(18)
    n, dur = len(STACK), 30
    steps = 48
    golden = math.pi * (3 - math.sqrt(5))
    words = []
    for i, word in enumerate(STACK):
        y0 = 1 - 2 * (i + 0.5) / n
        rad = math.sqrt(1 - y0 * y0)
        th = golden * i
        xs, ys, ops, fss = [], [], [], []
        for s in range(steps + 1):
            a = th + 2 * math.pi * s / steps
            x, z = rad * math.cos(a), rad * math.sin(a)
            y = y0 * math.cos(tilt) - z * math.sin(tilt)
            z = y0 * math.sin(tilt) + z * math.cos(tilt)
            depth = (z + 1) / 2  # 0 back, 1 front
            xs.append(f"{cx + r*x:.1f}")
            ys.append(f"{cy + r*y:.1f}")
            ops.append(f"{0.18 + 0.82*depth:.2f}")
            fss.append(f"{9 + 7*depth:.1f}")
        color = CYAN if i % 3 else GREEN
        anim = lambda attr, vals: (
            f'<animate attributeName="{attr}" values="{";".join(vals)}" dur="{dur}s" repeatCount="indefinite"/>'
        )
        words.append(
            f'<text x="{xs[0]}" y="{ys[0]}" text-anchor="middle" fill="{color}" '
            f'font-size="{fss[0]}" opacity="{ops[0]}">{escape(word)}'
            f'{anim("x", xs)}{anim("y", ys)}{anim("opacity", ops)}{anim("font-size", fss)}</text>'
        )
    body = (
        f'<circle cx="{cx}" cy="{cy}" r="{r+18}" fill="none" stroke="{LINE}"/>'
        f'<ellipse cx="{cx}" cy="{cy}" rx="{r+18}" ry="{(r+18)*0.3:.0f}" fill="none" stroke="{LINE}"/>'
        + "".join(words)
        + f'<text x="{w/2}" y="{h-18}" text-anchor="middle" font-size="12" fill="{MUTED}">Tech I build with</text>'
    )
    return svg(w, h, body)


# ------------------------------------------------------------ oss prs ----
def oss_prs(u: dict) -> str:
    prs = u["prs"]
    w = 860
    state = Counter(p["state"] for p in prs)
    per_repo = defaultdict(Counter)
    for p in prs:
        per_repo[p["repository"]["nameWithOwner"]][p["state"]] += 1
    repos = sorted(per_repo.items(), key=lambda kv: -sum(kv[1].values()))[:6]
    merged = sorted((p for p in prs if p["state"] == "MERGED"), key=lambda p: p["mergedAt"], reverse=True)[:3]
    opened = sorted((p for p in prs if p["state"] == "OPEN"), key=lambda p: p["createdAt"], reverse=True)[:3]
    h = 150 + 30 * max(len(repos), 1) + 40 + 22 * (len(merged) + len(opened)) + 70
    body = f'<text x="28" y="44" font-size="17" font-weight="700" fill="{CYAN}">Upstream pull requests</text>'
    body += f'<text x="28" y="66" font-size="12" fill="{MUTED}">PRs to open-source projects I do not own</text>'
    stats = [("merged", state["MERGED"], GREEN), ("open", state["OPEN"], CYAN),
             ("closed", state["CLOSED"], MUTED), ("projects", len(per_repo), TEXT)]
    for i, (label, val, color) in enumerate(stats):
        x = 470 + i * 96
        body += (
            f'<text x="{x}" y="46" font-size="26" font-weight="700" fill="{color}">{val}</text>'
            f'<text x="{x}" y="66" font-size="11" fill="{MUTED}">{label}</text>'
        )
    y = 110
    most = max((sum(c.values()) for _, c in repos), default=1)
    for name, c in repos:
        body += f'<text x="28" y="{y+12}" font-size="12.5" fill="{TEXT}">{escape(name)}</text>'
        x = 250
        for st, color in (("MERGED", GREEN), ("OPEN", CYAN), ("CLOSED", MUTED)):
            bw = 520 * c[st] / most
            if bw:
                body += (
                    f'<rect x="{x:.1f}" y="{y}" width="0" height="16" rx="3" fill="{color}">'
                    f'<animate attributeName="width" from="0" to="{max(bw-2,2):.1f}" dur="1.2s" fill="freeze"/></rect>'
                )
                x += bw
        body += f'<text x="{x+8:.1f}" y="{y+12}" font-size="12" fill="{MUTED}">{sum(c.values())}</text>'
        y += 30
    y += 24
    for label, items, color in (("latest merged", merged, GREEN), ("latest open", opened, CYAN)):
        if not items:
            continue
        body += f'<text x="28" y="{y}" font-size="12" font-weight="700" fill="{color}">{label}</text>'
        y += 22
        for p in items:
            title = p["title"] if len(p["title"]) <= 70 else p["title"][:67] + "…"
            body += (
                f'<text x="40" y="{y}" font-size="12"><tspan fill="{MUTED}">'
                f'{escape(p["repository"]["nameWithOwner"])}#{p["number"]}</tspan>'
                f'<tspan x="260" fill="{TEXT}">{escape(title)}</tspan></text>'
            )
            y += 22
        y += 10
    return svg(w, int(y + 16), body)


# ------------------------------------------------------- contributions ----
def calendar(u: dict):
    weeks = u["contributionsCollection"]["contributionCalendar"]["weeks"]
    days = [(wi, d["weekday"], d["contributionCount"], d["date"])
            for wi, wk in enumerate(weeks) for d in wk["contributionDays"]]
    counts = sorted(c for *_, c, _ in days if c)
    q = [counts[int(len(counts) * f)] if counts else 1 for f in (0.25, 0.5, 0.75)]
    return weeks, days, q


LEVELS = ["#161B22", "#0E4429", "#00A86B", GREEN, CYAN]


def level(c, q):
    if c == 0:
        return 0
    return 1 + sum(c > t for t in q)


def shade(hex_color, f):
    r, g, b = (int(hex_color[i:i + 2], 16) for i in (1, 3, 5))
    return "#%02X%02X%02X" % tuple(int(v * f) for v in (r, g, b))


def skyline(u: dict) -> str:
    weeks, days, q = calendar(u)
    w, h = 860, 400
    W, D = (14.2, 3.4), (-7.0, 6.0)
    ox, oy = 70, 150
    top = max((c for *_, c, _ in days), default=1) or 1

    def p(a, b, z=0):
        return ox + a * W[0] + b * D[0], oy + a * W[1] + b * D[1] - z

    body = ""
    for wi, d, c, _ in sorted(days, key=lambda t: (t[0] + t[1], t[0])):
        z = 3 + 130 * (c / top) ** 0.7 if c else 1.5
        col = LEVELS[level(c, q)]
        g = 0.12
        a0, a1, b0, b1 = wi + g, wi + 1 - g, d + g, d + 1 - g
        pts = lambda *ps: " ".join(f"{x:.1f},{y:.1f}" for x, y in ps)
        face_top = pts(p(a0, b0, z), p(a1, b0, z), p(a1, b1, z), p(a0, b1, z))
        face_front = pts(p(a0, b1, 0), p(a1, b1, 0), p(a1, b1, z), p(a0, b1, z))
        face_right = pts(p(a1, b0, 0), p(a1, b1, 0), p(a1, b1, z), p(a1, b0, z))
        body += (
            f'<g class="b" style="animation-delay:{wi*0.025:.2f}s">'
            f'<polygon points="{face_right}" fill="{shade(col, .55)}"/>'
            f'<polygon points="{face_front}" fill="{shade(col, .75)}"/>'
            f'<polygon points="{face_top}" fill="{col}"/></g>'
        )
    total = u["contributionsCollection"]["contributionCalendar"]["totalContributions"]
    best = max(days, key=lambda t: t[2])
    body += (
        f'<text x="28" y="40" font-size="17" font-weight="700" fill="{CYAN}">Contribution skyline</text>'
        f'<text x="28" y="62" font-size="12" fill="{MUTED}">{total} contributions in the last year · '
        f'busiest day {best[3]} ({best[2]})</text>'
    )
    style = "@keyframes rise{from{opacity:0;transform:translateY(14px)}to{opacity:1}}.b{animation:rise .7s ease-out both}"
    return svg(w, h, body, style)


def heatmap(u: dict) -> str:
    weeks, days, q = calendar(u)
    w, cell, gap = 860, 12, 3
    x0, y0 = 52, 74
    body = ""
    for wi, d, c, date in days:
        x, y = x0 + wi * (cell + gap), y0 + d * (cell + gap)
        body += (
            f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="2.5" fill="{LEVELS[level(c, q)]}">'
            f"<title>{date}: {c}</title></rect>"
        )
    last = None
    for wi, wk in enumerate(weeks):
        m = wk["contributionDays"][0]["date"][5:7]
        if m != last and wi < len(weeks) - 2:
            name = dt.date(2000, int(m), 1).strftime("%b")
            body += f'<text x="{x0 + wi*(cell+gap)}" y="{y0-10}" font-size="11" fill="{MUTED}">{name}</text>'
            last = m
    for d, name in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        body += f'<text x="20" y="{y0 + d*(cell+gap) + 10}" font-size="10" fill="{MUTED}">{name}</text>'
    ly = y0 + 7 * (cell + gap) + 22
    body += f'<text x="{w-210}" y="{ly+10}" font-size="11" fill="{MUTED}">less</text>'
    body += "".join(
        f'<rect x="{w-178 + i*16}" y="{ly}" width="{cell}" height="{cell}" rx="2.5" fill="{c}"/>'
        for i, c in enumerate(LEVELS)
    )
    body += f'<text x="{w-92}" y="{ly+10}" font-size="11" fill="{MUTED}">more</text>'
    active = sum(1 for *_, c, _ in days if c)
    streak = best_streak = 0
    for *_, c, _ in days:
        streak = streak + 1 if c else 0
        best_streak = max(best_streak, streak)
    body += (
        f'<text x="28" y="36" font-size="17" font-weight="700" fill="{CYAN}">Last year on GitHub</text>'
        f'<text x="{w-28}" y="36" text-anchor="end" font-size="12" fill="{TEXT}">'
        f"{active} active days · longest streak {best_streak} days</text>"
        f'<text x="28" y="{ly+10}" font-size="11" fill="{MUTED}">updated {dt.date.today().isoformat()}</text>'
    )
    return svg(w, ly + 32, body)


def main() -> None:
    u = fetch()
    write("header.svg", header(u))
    write("ascii-logo.svg", ascii_logo(u))
    write("info-card.svg", info_card(u))
    write("globe.svg", globe(u))
    write("tech-sphere.svg", tech_sphere(u))
    write("oss-prs.svg", oss_prs(u))
    write("contrib-skyline.svg", skyline(u))
    write("contrib-heatmap.svg", heatmap(u))


if __name__ == "__main__":
    main()
