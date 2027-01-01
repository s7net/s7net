# /// script
# dependencies = ["fonttools", "brotli"]
# ///
"""Draws the SVGs in this folder. Run: uv run art/build.py"""
import json, math, re, tempfile, urllib.request
import xml.etree.ElementTree as ET
from functools import cache, partial
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

OUT = Path(__file__).parent
CDN = "https://cdn.jsdelivr.net/npm"
CACHE = Path(tempfile.gettempdir()) / "s7net-art"
CACHE.mkdir(exist_ok=True)

THEMES = {
    "dark": dict(fg="#f0f6fc", dim="#9198a1", line="#8b949e", faint="#3d444d", top="#232a33", left="#12171e", right="#1a2028",
                 rail="#151b23", shade=.35, panel="#0d1117", good="#62c073", bad="#ff6166", wait="#ffb224", alert="#52a8ff"),
    "light": dict(fg="#1f2328", dim="#59636e", line="#59636e", faint="#d1d9e0", top="#ffffff", left="#dfe4ea", right="#eff2f5",
                  rail="#eff2f5", shade=.07, panel="#ffffff", good="#1a7f37", bad="#cf222e", wait="#9a6700", alert="#0969da"),
}


def fetch(path):
    file = CACHE / re.sub(r"\W", "_", path)
    if not file.exists():
        file.write_bytes(urllib.request.urlopen(f"{CDN}/{path}").read())
    return file


# ---- text, drawn as outlines because GitHub shows these files without web fonts

@cache
def font(name, weight):
    f = TTFont(fetch(f"@fontsource-variable/{name}@5/files/{name}-latin-wght-normal.woff2"))
    f = instantiateVariableFont(f, {"wght": weight})
    return f, f.getGlyphSet(), f.getBestCmap()


def width(s, size, name="geist", weight=400):
    f, glyphs, cmap = font(name, weight)
    return sum(glyphs[cmap[ord(c)]].width for c in s) * size / f["head"].unitsPerEm


def text(s, x, y, size, fill, name="geist", weight=400, anchor="start", extra=""):
    f, glyphs, cmap = font(name, weight)
    k = size / f["head"].unitsPerEm
    if anchor == "middle":
        x -= width(s, size, name, weight) / 2
    pen = SVGPathPen(glyphs, ntos=lambda n: f"{n:.1f}".removesuffix(".0"))
    for c in s:
        g = glyphs[cmap[ord(c)]]
        g.draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
        x += g.width * k
    return f'<path fill="{fill}" stroke="none" {extra} d="{pen.getCommands()}"/>'


def mono(*a, **k):
    return text(*a, name="geist-mono", **k)


# ---- isometric view: x runs down to the right, y down to the left, z up (same as s7net.ir)

TURN = math.sqrt(0.5) * 1.2
TILT = TURN * 0.62
TALL = math.sqrt(1 - 0.62**2) * 1.2


def at(x, y, z=0):
    return (x - y) * TURN, (x + y) * TILT - z * TALL


def plane(a, b, c, d, origin, body):
    m = " ".join(f"{n:.3f}" for n in (a, b, c, d, *origin))
    return f'<g transform="matrix({m})">{body}</g>'


def top(x, y, z, body):
    return plane(TURN, TILT, -TURN, TILT, at(x, y, z), body)


def left(x, y, z, body):
    return plane(TURN, TILT, 0, TALL, at(x, y, z), body)


def right(x, y, z, body):
    return plane(TURN, -TILT, 0, TALL, at(x, y, z), body)


def box(x, y, z, w, d, h):
    def face(kind, *pts):
        p = " ".join("%.1f,%.1f" % at(*q) for q in pts)
        return f'<polygon class="{kind}" points="{p}"/>'
    return (face("l", (x, y+d, z), (x+w, y+d, z), (x+w, y+d, z+h), (x, y+d, z+h))
            + face("r", (x+w, y, z), (x+w, y+d, z), (x+w, y+d, z+h), (x+w, y, z+h))
            + face("t", (x, y, z+h), (x+w, y, z+h), (x+w, y+d, z+h), (x, y+d, z+h)))


# ---- hero: nine servers; one falls over, the others take its work, it comes back

GAP, SIZE, SLAB = 94, 50, 13
VISITORS = 505  # how far down its line the visitors stand
LOOP = 20  # seconds; two servers fail in it, half a loop apart
VICTIMS = {8: "a", 2: "b"}
FALLEN = [(-4, 0, -2), (15, 13, 5), (-20, 20, -7), (10, 34, 9)]


def frames(name, *steps):
    return f"@keyframes {name}{{" + "".join(f"{s * 100 / LOOP:g}%{{{css}}}" for s, css in steps) + "}"


def hero_css(c):
    css = [
        "*{vector-effect:non-scaling-stroke}",
        f".t{{fill:{c['top']}}}.l{{fill:{c['left']}}}.r{{fill:{c['right']}}}",
        f".pulse{{stroke:{c['good']};stroke-width:1.5;stroke-dasharray:18 82;animation:pulse 2.4s linear infinite}}",
        f".floor>*{{fill:{c['rail']};stroke:{c['faint']}}}",
        f".idle{{opacity:0;animation:idle {LOOP // 2}s linear infinite}}@keyframes idle{{0%,19%{{opacity:1}}21%,97%{{opacity:0}}100%{{opacity:1}}}}",
        "@keyframes pulse{from{stroke-dashoffset:100}to{stroke-dashoffset:0}}",
        ".busy,.b.say{opacity:0}",
        f".a,.b{{animation:{LOOP}s linear infinite}}.b{{animation-delay:-{LOOP // 2}s}}",
        ".cut{animation-name:cut}.edge{animation-name:edge}.busy{animation-name:busy}",
        frames("cut", (0, "opacity:1"), (2, "opacity:1"), (2.01, "opacity:0"), (6.8, "opacity:0"), (6.81, "opacity:1"), (LOOP, "opacity:1")),
        frames("busy", (0, "opacity:0"), (2.4, "opacity:0"), (2.6, "opacity:1"), (6.8, "opacity:1"), (7, "opacity:0"), (LOOP, "opacity:0")),
        frames("edge", (0, f"stroke:{c['line']}"), (2, f"stroke:{c['line']}"), (2.1, f"stroke:{c['bad']}"), (5.4, f"stroke:{c['bad']}"),
               (5.6, f"stroke:{c['wait']}"), (6.8, f"stroke:{c['wait']}"), (7.2, f"stroke:{c['line']}"), (LOOP, f"stroke:{c['line']}")),
    ]
    for n, (x, y, turn) in enumerate(FALLEN):
        down = f"transform:translate({x}px,{y}px) rotate({turn}deg)"
        css.append(f".s{n}{{animation-name:s{n}}}" + frames(
            f"s{n}", (0, "transform:none"), (2, "transform:none;animation-timing-function:cubic-bezier(.55,0,.9,.6)"), (2.4, down),
            (6.2, down + ";animation-timing-function:cubic-bezier(.34,1.5,.64,1)"), (6.8, "transform:none"), (LOOP, "transform:none")))
    for n, start in enumerate((2.1, 2.7, 3.3, 6.8)):
        css.append(f".say{n}{{animation-name:say{n}}}" + frames(
            f"say{n}", (0, "opacity:0"), (start, "opacity:0"), (start + .2, "opacity:1"), (9.4, "opacity:1"), (9.7, "opacity:0"), (LOOP, "opacity:0")))
    css.append("@media(prefers-reduced-motion:reduce){*{animation:none!important}.pulse{display:none}}")
    return "".join(css)


def server(i, c):
    x, y = i % 3 * GAP, i // 3 * GAP
    who = VICTIMS.get(i)
    cx, cy = at(x + SIZE / 2, y + SIZE / 2, 20)
    out = []
    for n in range(4):
        z = 2 + n * (SLAB + 3)
        lamp = lambda fill, cls="": f'<rect x="5" y="4.5" width="13" height="4" rx="1" stroke="none" fill="{fill}" class="{cls}"/>'
        front = f'<path opacity=".6" d="{"".join(f"M{24 + o * 3.4:.1f} 3.5v6" for o in range(6))}"/>' + lamp(c["faint"])
        if n == 0:
            front += lamp(c["good"], f"cut {who}" if who else "")
        if n == 1:  # a second lamp while this server does somebody else's work
            front += "".join(lamp(c["good"], f"busy {v}") for v in "ab" if v != who)
        body = box(x, y, z, SIZE, SIZE, SLAB) + left(x, y + SIZE, z + SLAB, front)
        body += right(x + SIZE, y + SIZE, z + SLAB, f'<path opacity=".4" d="{"".join(f"M{8 + o * 5} 6.5h2" for o in range(7))}"/>')
        if n == 3:
            body += top(x, y, z + SLAB, mono(f"web-{i + 1}", SIZE / 2, SIZE / 2 + 4, 12, c["fg"], weight=500, anchor="middle"))
        slab = f' class="s{n} {who}" style="transform-origin:{cx:.1f}px {cy:.1f}px"' if who else ""
        out.append(f"<g{slab}>{body}</g>")
    return f'<g class="{f"edge {who}" if who else ""}">{"".join(out)}</g>'


def cluster(c, visitors):
    mid = GAP + SIZE / 2
    wires, pulses = [], []
    for i in range(9):
        d = f"M-62 {mid:g}H-26V{i // 3 * GAP + SIZE / 2:g}H{i % 3 * GAP}"
        who = VICTIMS.get(i)
        wires.append(f'<path d="{d}" opacity=".45"/>')
        p = f'<path d="{d}" pathLength="100" class="pulse" style="animation-delay:{-(i * 5 % 9) * .27:.2f}s"/>'
        pulses.append(f'<g class="cut {who}">{p}</g>' if who else p)
    entry = f"M-86 {VISITORS if visitors else 700}V{GAP + 49}"
    shade = "".join(f'<rect x="{i % 3 * GAP + 4}" y="{i // 3 * GAP + 6}" width="{SIZE + 12}" height="{SIZE}" fill="#000" opacity="{c["shade"]}" stroke="none"/>'
                    for i in range(9))
    ground = f'{shade}<path d="{entry}" stroke="{c["faint"]}" stroke-width="1.5"/><path d="{entry}" pathLength="100" class="pulse"/>'
    floor = f'<g class="floor">{box(-44, -20, -9, GAP * 2 + SIZE + 64, GAP * 2 + SIZE + 40, 8)}</g>'
    arrows = "M11 24H20M20 24 34 12M20 24H36M20 24 34 36M29 11.5l5.5 .2-1 5.3M32 20l4.5 4-4.5 4M33.5 31l1 5.3-5.5 .2"
    order = sorted(range(9), key=lambda i: i % 3 + i // 3)  # back to front
    globe = "M36 24a12 12 0 1 1-24 0a12 12 0 1 1 24 0M12 24h24M24 12c8 7 8 17 0 24c-8-7-8-17 0-24"
    people = (box(-110, VISITORS, 0, 48, 48, 12)
              + top(-110, VISITORS, 12, f'<path stroke="{c["alert"]}" stroke-width="1.5" d="{globe}"/>')) if visitors else ""
    return (floor + top(0, 0, 0, ground + "".join(wires + pulses)) + box(-110, GAP + 1, 0, 48, 48, 12)
            + top(-110, GAP + 1, 12, f'<path stroke="{c["good"]}" stroke-width="1.5" d="{arrows}"/>')
            + "".join(server(i, c) for i in order) + people)


TIMES = {"a": ("03:12:04", "03:12:04", "03:12:05", "03:12:09"), "b": ("17:40:31", "17:40:31", "17:40:32", "17:40:36")}


def log(c, x, y, w, size):
    step = size * 1.85
    row = lambda n: y + 14 + step * n + size
    out = [f'<rect x="{x + .5}" y="{y + .5}" width="{w - 1}" height="{step * 4 + 20:.0f}" rx="6" fill="{c["rail"]}" stroke="{c["faint"]}"/>',
           mono("9 servers are running", x + 16, row(0), size, c["dim"], extra='class="idle"')]
    for i, who in VICTIMS.items():
        lines = [(f"web-{i + 1} went down", "bad"), ("traffic moved to the other 8", "fg"),
                 ("alert sent on Telegram", "alert"), (f"web-{i + 1} restarted by itself", "good")]
        for n, (s, tone) in enumerate(lines):
            line = mono(TIMES[who][n], x + 16, row(n), size, c["dim"]) + mono(s, x + 16 + width("0" * 10, size, "geist-mono"), row(n), size, c[tone], weight=500)
            out.append(f'<g class="say say{n} {who}">{line}</g>')
    return "".join(out)


def svg(w, h, css, body, c):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" fill="none" stroke="{c["line"]}" '
            f'stroke-linejoin="round" stroke-linecap="round"><style>{css}</style>{body}</svg>')


def hero(c, phone):
    name = "~/AmirHossein"
    if phone:
        w, h, scene, at_log = 400, 566, "translate(208 200) scale(.8)", (0, 444, 400, 13)
        labels = ""
        body = mono(name, -2, 44, 51, c["fg"], weight=600)
        body += text("DevOps engineer. I run Linux servers", 2, 80, 19, c["dim"]) + text("and build tools for them.", 2, 106, 19, c["dim"])
    else:
        w, h, scene, at_log = 880, 540, "translate(622 244) scale(1.02)", (0, 184, 332, 13)
        labels = mono("load balancer", 447, 210, 13, c["dim"], anchor="middle") + mono("visitors", 132, 507, 13, c["dim"])
        body = mono(name, -4, 88, 112, c["fg"], weight=600)
        body += text("DevOps engineer. I run Linux servers and build tools for them.", 2, 134, 23, c["dim"])
    return svg(w, h, hero_css(c), body + f'<g transform="{scene}">{cluster(c, not phone)}</g>' + labels + log(c, *at_log), c)


# ---- stack: a server rack, one unit per topic

# name, simple-icons slug, or "lucide:<icon>" with a colour for topics and brands simple-icons doesn't carry
STACK = {
    "Systems": [("Debian", "debian"), ("Ubuntu", "ubuntu"), ("AlmaLinux", "almalinux"), ("CentOS", "centos"), ("Alpine", "alpinelinux")],
    "Hosting": [("Hetzner", "hetzner"), ("Azure", "lucide:cloud", "#3b9eff"), ("DigitalOcean", "digitalocean"),
                ("Infomaniak", "infomaniak"), ("Cloudflare", "cloudflare"), ("Asiatech", "lucide:server", "#ffb224")],
    "Infrastructure": [("Docker", "docker"), ("Kubernetes", "kubernetes"), ("Terraform", "terraform"), ("Ansible", "ansible"), ("Nginx", "nginx")],
    "Delivery": [("GitHub Actions", "githubactions"), ("GitLab CI", "gitlab")],
    "Monitoring": [("Prometheus", "prometheus"), ("Grafana", "grafana"), ("Netdata", "netdata"), ("ELK Stack", "elasticstack"),
                   ("Datadog", "datadog"), ("New Relic", "newrelic")],
    "Networking": [("Routing", "lucide:route", "#ffb224"), ("Firewalls", "lucide:brick-wall", "#ff6166"), ("Tunnels", "lucide:cable", "#62c073"),
                   ("Xray Core", "lucide:waypoints", "#a78bfa"), ("CDN", "lucide:globe", "#52a8ff")],
    "Data": [("MySQL", "mysql"), ("PostgreSQL", "postgresql"), ("MongoDB", "mongodb"), ("Redis", "redis"), ("SQLite", "sqlite"),
             ("S3", "lucide:database", "#62c073"), ("Rclone", "rclone")],
    "Languages": [("Bash", "gnubash"), ("Python", "python"), ("PHP", "php"), ("Go", "go"), ("TypeScript", "typescript"), ("C++", "cplusplus")],
}


def luminance(rgb):
    r, g, b = ((v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4) for v in rgb)
    return .2126 * r + .7152 * g + .0722 * b


def readable(hexa, ground):
    """Moves a brand colour towards white or black until it stands out from the panel, more so on dark where thin logos fade."""
    parse = lambda h: [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    rgb, back = parse(hexa), luminance(parse(ground))
    goal, ratio = (1, 4.5) if back < .5 else (0, 3)
    while (max(luminance(rgb), back) + .05) / (min(luminance(rgb), back) + .05) < ratio:
        rgb = [v + (goal - v) * .08 for v in rgb]
    return "#" + "".join(f"{round(v * 255):02x}" for v in rgb)


@cache
def brands():
    data = json.loads(fetch("simple-icons@16.42.0/data/simple-icons.json").read_text())
    return {re.sub(r"[^a-z0-9]", "", i.get("slug") or i["title"].lower().replace("+", "plus").replace(".", "dot")): "#" + i["hex"] for i in data}


def icon(x, y, size, c, slug, color=None):
    place = f'transform="translate({x:.1f} {y:.1f}) scale({size / 24:.3f})"'
    if slug.startswith("lucide:"):
        inner = re.search(r"<svg[^>]*>(.*)</svg>", fetch(f"lucide-static@0.462.0/icons/{slug[7:]}.svg").read_text(), re.S)[1]
        return f'<g {place} stroke="{readable(color, c["panel"])}" stroke-width="2">{re.sub(r"\s+", " ", inner).strip()}</g>'
    d = re.search(r' d="([^"]+)"', fetch(f"simple-icons@16.42.0/icons/{slug}.svg").read_text())[1]
    return f'<path {place} stroke="none" fill="{readable(brands()[slug], c["panel"])}" d="{d}"/>'


def stack(c, phone):
    w = 400 if phone else 880
    rail, size, glyph, row = (18, 16, 18, 31) if phone else (30, 16.5, 20, 34)
    start = rail + 16 if phone else rail + 176
    end = w - rail - (10 if phone else 44)
    gap = 18 if phone else 24
    y, units = 14, []
    for u, (title, items) in enumerate(STACK.items()):
        lines, x = [[]], start
        for item in items:
            need = glyph + 8 + width(item[0], size, weight=500)
            if x + need > end:
                lines.append([])
                x = start
            lines[-1].append((x, item))
            x += need + gap
        head = 32 if phone else 0
        h = head + len(lines) * row + (14 if phone else 20)
        body = f'<rect x="{rail}" y="{y}" width="{w - rail * 2}" height="{h}" rx="3" fill="{c["panel"]}" stroke="{c["faint"]}"/>'
        for side in (rail / 2, w - rail / 2):  # screws that hold the unit in the rack
            for sy in (y + 10, y + h - 10):
                body += f'<circle cx="{side:g}" cy="{sy}" r="3"/><path d="M{side - 1.6:g} {sy + 1.6:g}l3.2-3.2"/>'
        title_y = y + 26 if phone else y + h / 2 + 6
        body += text(title, rail + 16, title_y, size + 1, c["fg"], weight=600)
        lamp_y = y + 20 if phone else y + h / 2
        for n in range(2):
            lamp = f'class="lamp" style="animation-delay:{-(u * 7 % 8) * .45:.2f}s"' if n else ""
            body += f'<circle cx="{w - rail - 16 - n * 11}" cy="{lamp_y:g}" r="3" stroke="none" fill="{c["good"]}" {lamp}/>'
        for r, line in enumerate(lines):
            mid = y + head + (7 if phone else 10) + r * row + row / 2
            for x, (label, *rest) in line:
                body += icon(x, mid - glyph / 2, glyph, c, *rest) + text(label, x + glyph + 8, mid + size * .35, size, c["fg"], weight=500)
        units.append(body)
        y += h + 5
    h = y + 9
    frame = "".join(f'<rect x="{x}" y=".5" width="{rail - 1}" height="{h - 1}" rx="3" fill="{c["rail"]}"/>' for x in (.5, w - rail + .5))
    frame += "".join(f'<path d="M{rail} {y0}H{w - rail}"/>' for y0 in (5, h - 5))
    css = ".lamp{animation:lamp 3.6s steps(1) infinite}@keyframes lamp{0%,46%,54%{opacity:1}42%,50%{opacity:.25}}@media(prefers-reduced-motion:reduce){.lamp{animation:none}}"
    return svg(w, h, css, frame + "".join(units), c)


# ---- command-line tools: what each one prints, shortened from its real output

CHECK = "\u2713"  # drawn by hand, the font has no check mark
TOOLS = {
    "gsh": ("SSH to all your servers from one jump host. Names, tags, tunnels and commands on many servers at once.", [
        ("$ gsh ls @web", "fg"),
        ("NAME  HOST        USER  PORT  JUMP  KEY  TAGS", "dim"),
        ("web1  192.0.2.10  root  22    edge  -    web", "fg"),
        ("web2  192.0.2.11  root  22    edge  -    web", "fg"),
        ("", "fg"),
        ("2 server(s)", "fg")]),
    "archiver": ("Encrypted backups of databases and files, kept on your server or sent to Telegram and Discord.", [
        ("$ archiver run", "fg"),
        ("--- [db] type=database ---", "fg"),
        ("[INFO]  Dumping mysql: shop @ localhost:3306", "fg"),
        ("[INFO]  Encrypted: db-2027-01-01_03-00-00.tar.gz.enc", "fg"),
        ("--- [www] type=files ---", "fg"),
        ("[INFO]  Encrypted: www-2027-01-01_03-00-09.tar.gz.enc", "fg")]),
    "certy": ("Free SSL certificates with one command, even without root on shared cPanel hosting. Renews them by itself.", [
        ("$ certy -d example.com --wildcard", "fg"),
        ("Requesting SSL for example.com *.example.com", "dim"),
        (CHECK + " DNS record added via cPanel", "fg"),
        ("Waiting for DNS...", "dim"),
        (CHECK + " SSL ready for example.com", "fg"),
        (CHECK + " Installed on cPanel: example.com", "fg")]),
    "zone cloner": ("Copies a Cloudflare zone's rules and settings to another domain or account. Never touches DNS records.", [
        ("$ python3 cloudflare_clone.py --dry-run", "fg"),
        (CHECK + " Source zone found", "fg"),
        (CHECK + " Target zone found", "fg"),
        (CHECK + " API access verified", "fg"),
        ("DNS", "fg"),
        ("  NOT TOUCHED", "good")]),
}


def wrap(s, size, limit):
    lines = [""]
    for word in s.split():
        longer = f"{lines[-1]} {word}".strip()
        if width(longer, size) > limit:
            lines.append(word)
        else:
            lines[-1] = longer
    return lines


def tool(c, phone, name):
    about, output = TOOLS[name]
    size, step = (11.5, 20) if phone else (14.5, 23)
    about_size = 17
    lines = wrap(about, about_size, 390 if phone else 290)
    px, py = (0, 52 + len(lines) * 24) if phone else (330, 0)
    w, ph = 400 if phone else 880, len(output) * step + 30
    body = mono(name, 1, 26 if phone else 36, 26, c["fg"], weight=600)
    for n, line in enumerate(lines):
        body += text(line, 1, (54 if phone else 68) + n * 24, about_size, c["dim"])
    body += f'<rect x="{px + .5}" y="{py + .5}" width="{w - px - 1}" height="{ph - 1}" rx="6" fill="{c["rail"]}" stroke="{c["faint"]}"/>'
    em = width("0", size, "geist-mono")
    assert all(len(s) * em < w - px - 28 for s, _ in output), f"{name}: output is wider than its terminal"
    for n, (s, tone) in enumerate(output):
        x, y = px + 16, py + 18 + n * step + size * .8
        for mark, color in (("$", "good"), (CHECK, "good"), ("[INFO]", "alert")):
            if s.startswith(mark):
                body += (f'<path d="M{x + 1:g} {y - 4:.1f}l2.5 3 4.5-7.5" stroke="{c[color]}" stroke-width="1.6"/>' if mark == CHECK
                         else mono(mark, x, y, size, c[color], weight=500))
                s = " " * len(mark) + s[len(mark):]
        body += mono(s, x, y, size, c[tone], weight=600 if n == 0 else 400)
    return svg(w, py + ph + (26 if phone else 12), "", body, c)  # room before the next tool


for theme, colours in THEMES.items():
    for phone in (False, True):
        for name, draw in (("hero", hero), ("stack", stack), *((f"tool-{t.replace(' ', '-')}", partial(tool, name=t)) for t in TOOLS)):
            file = OUT / f"{name}-{theme}{'-phone' if phone else ''}.svg"
            file.write_text(draw(colours, phone))
            ET.parse(file)  # GitHub shows nothing at all for broken XML
            print(file.name, file.stat().st_size // 1024, "KB")
