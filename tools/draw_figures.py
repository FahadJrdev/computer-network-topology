"""Draw the topology diagrams as SVG (same visual language as the charts).

  python tools/draw_figures.py      # writes figures/fig-*.svg
  python tools/svg2png.py           # PNG copies for the Word/PDF report

Facts drawn here come from Goni & Shameem (2024), Figure 1 and pp. 143-144.
The split of switches and computers per floor is ASSUMED (see analysis/topology.py).
"""

import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIG = ROOT / "figures"
DATA = json.loads((ROOT / "analysis" / "results.json").read_text(encoding="utf-8"))

STYLE = """
  <style>
    .box{fill:#fff;stroke:#334155;stroke-width:1.4}
    .net{fill:#eef2ff;stroke:#3730a3;stroke-width:1.4}
    .rt{fill:#fff7ed;stroke:#c2410c;stroke-width:1.5}
    .srv{fill:#fdf4ff;stroke:#a21caf;stroke-width:1.4}
    .core{fill:#f0fdfa;stroke:#0f766e;stroke-width:1.6}
    .sw{fill:#ecfeff;stroke:#0e7490;stroke-width:1.3}
    .ap{fill:#f0fdf4;stroke:#15803d;stroke-width:1.3}
    .pc{fill:#f8fafc;stroke:#64748b;stroke-width:1.1}
    .bld{fill:#f8fafc;stroke:#94a3b8;stroke-width:1.2;stroke-dasharray:5 4}
    .card{fill:#ffffff;stroke:#cbd5e1;stroke-width:1.2}
    .link{stroke:#475569;stroke-width:1.7;fill:none}
    .thin{stroke:#64748b;stroke-width:1.1;fill:none}
    .fibre{stroke:#ea580c;stroke-width:2.2;fill:none}
    .dash{stroke:#475569;stroke-width:1.5;fill:none;stroke-dasharray:6 5}
    .t{font-size:13px;fill:#0f172a;text-anchor:middle}
    .tb{font-size:13px;fill:#0f172a;text-anchor:middle;font-weight:600}
    .s{font-size:11px;fill:#475569;text-anchor:middle}
    .sl{font-size:11px;fill:#475569}
    .tl{font-size:12.5px;fill:#0f172a}
    .h{font-size:12px;fill:#334155;font-weight:700;letter-spacing:.05em}
    .ip{font-size:11px;fill:#3730a3;font-family:Consolas,monospace}
    .ipm{font-size:11px;fill:#3730a3;font-family:Consolas,monospace;text-anchor:middle}
    .spof{fill:#fef2f2;stroke:#b91c1c;stroke-width:1.1}
    .spt{font-size:10.5px;fill:#991b1b;font-weight:700;text-anchor:middle}
    .ok{fill:#f0fdf4;stroke:#15803d;stroke-width:1.1}
    .okt{font-size:10.5px;fill:#166534;font-weight:700;text-anchor:middle}
    .dec{fill:#fff7ed;stroke:#c2410c;stroke-width:1.5}
    .proc{fill:#eef2ff;stroke:#3730a3;stroke-width:1.4}
    .term{fill:#f0fdfa;stroke:#0f766e;stroke-width:1.6}
    .arrow{stroke:#334155;stroke-width:1.6;fill:none;marker-end:url(#ah)}
    .yes{font-size:11.5px;fill:#166534;font-weight:700}
    .no{font-size:11.5px;fill:#b91c1c;font-weight:700}
    .node{fill:#e0e7ff;stroke:#3730a3;stroke-width:1.4}
    .hub{fill:#ccfbf1;stroke:#0f766e;stroke-width:1.6}
    .ptitle{font-size:15px;fill:#1e1b4b;font-weight:700;text-anchor:middle}
    .here{fill:#fff7ed;stroke:#c2410c;stroke-width:2.2}
  </style>
  <defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
    <path d="M0,0 L10,5 L0,10 z" fill="#334155"/></marker></defs>
"""


def svg(name, w, h, body):
    out = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
           f'font-family="Segoe UI, Helvetica, Arial, sans-serif">{STYLE}'
           f'  <rect width="{w}" height="{h}" fill="#ffffff"/>\n{body}\n</svg>\n')
    (FIG / f"{name}.svg").write_text(out, encoding="utf-8")


def box(cls, x, y, w, h, title, *subs, r=8, bold=True):
    s = f'  <rect class="{cls}" x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}"/>\n'
    cy = y + h / 2 - 7 * len(subs) + 4
    s += f'  <text class="{"tb" if bold else "t"}" x="{x + w / 2}" y="{cy}">{title}</text>\n'
    for i, sub in enumerate(subs):
        cls_s = "ipm" if sub.startswith("@") else "s"
        s += f'  <text class="{cls_s}" x="{x + w / 2}" y="{cy + 15 * (i + 1)}">{sub.lstrip("@")}</text>\n'
    return s


def tag(x, y, text, cls="spof"):
    w = 7 * len(text) + 14
    t = "spt" if cls == "spof" else "okt"
    return (f'  <rect class="{cls}" x="{x}" y="{y}" width="{w}" height="20" rx="10"/>\n'
            f'  <text class="{t}" x="{x + w / 2}" y="{y + 14}">{text}</text>\n')


def line(x1, y1, x2, y2, cls="link"):
    return f'  <path class="{cls}" d="M{x1} {y1} L{x2} {y2}"/>\n'


def cloud(cx, cy, label, sub):
    return (f'  <ellipse class="net" cx="{cx}" cy="{cy}" rx="108" ry="34"/>\n'
            f'  <text class="tb" x="{cx}" y="{cy - 2}">{label}</text>\n'
            f'  <text class="s" x="{cx}" y="{cy + 14}">{sub}</text>\n')


FLOOR_ORDER = ["6th", "5th", "4th", "3rd", "2nd", "1st", "Ground"]


def switches_on(floor):
    return [s for s in DATA["switches"] if s["floor"] == floor]


# ---------------------------------------------------------------------------
def fig_documented():
    b = ""
    X = 40; W = 230; C = X + W / 2
    b += cloud(C, 58, "Internet", "ISP: BTCL")
    b += f'  <text class="ip" x="{C + 10}" y="110">BTCL side 123.49.52.42</text>\n'
    b += line(C, 92, C, 122, "fibre")
    b += box("box", X, 122, W, 44, "Media converter", "fibre ↔ copper Ethernet")
    b += f'  <text class="ip" x="{C + 10}" y="186">Gi0/0 123.49.52.41</text>\n'
    b += line(C, 166, C, 196)
    b += box("rt", X, 196, W, 48, "Router · Cisco 2901", "@Gi0/1 123.49.39.97")
    b += f'  <text class="ip" x="{C + 10}" y="264">WAN 123.49.39.100 /29</text>\n'
    b += line(C, 244, C, 274)
    b += box("srv", X, 274, W, 66, "Proxy server · Dell T320", "Linux + Squid, two network cards", "@LAN 192.168.10.1 /24")
    b += line(C, 340, C, 376)
    b += box("core", X, 376, W, 48, "Core switch · Cisco 2960", "managed, LAN backbone")
    for y in (134, 210, 296, 390):
        b += tag(X + W + 8, y, "single point of failure")

    # building
    BX, BY, BW = 480, 440, 600
    rows = len(FLOOR_ORDER)
    RH = 40
    b += f'  <rect class="bld" x="{BX}" y="{BY}" width="{BW}" height="{rows * RH + 46}" rx="10"/>\n'
    b += f'  <text class="h" x="{BX + 16}" y="{BY + rows * RH + 34}">BAEC HEAD QUARTER · 7 FLOORS · 18 FLOOR SWITCHES</text>\n'
    riser = BX + 72
    top = BY + 12 + RH / 2
    b += line(X + W, 416, riser, 416)
    b += line(riser, 416, riser, top + (rows - 1) * RH)
    for i, fl in enumerate(FLOOR_ORDER):
        y = BY + 12 + i * RH
        cy = y + RH / 2
        sws = switches_on(fl)
        pcs = sum(s["computers"] for s in sws)
        b += f'  <text class="sl" x="{BX + 14}" y="{cy + 4}">{fl}</text>\n'
        first = riser + 34
        last = first + (len(sws) - 1) * 84
        b += line(riser, cy, last, cy, "thin")
        for k, s in enumerate(sws):
            sx = first + k * 84
            b += f'  <rect class="sw" x="{sx - 4}" y="{cy - 13}" width="66" height="26" rx="5"/>\n'
            b += f'  <text class="t" x="{sx + 29}" y="{cy + 4}" font-size="12">{s["switch"]}</text>\n'
        b += f'  <text class="tl" x="{BX + 400}" y="{cy + 4}">→ {pcs} computers</text>\n'

    # summary card bottom-left
    b += f'  <rect class="card" x="40" y="470" width="400" height="180" rx="10"/>\n'
    lines = [("h", "THE LAN IN NUMBERS"),
             ("tl", f"{DATA['total_computers']} computers (paper: “more than 90”)"),
             ("tl", "18 floor switches on 7 floors"),
             ("tl", "1 core switch, 1 router, 1 proxy server"),
             ("tl", "One flat subnet: 192.168.10.0/24"),
             ("tl", "Cat-6 UTP cable, RJ-45 connectors"),
             ("sl", "Split per floor: ASSUMED. Totals: the paper.")]
    for i, (c, t) in enumerate(lines):
        b += f'  <text class="{c}" x="58" y="{498 + i * 22}">{t}</text>\n'

    # facts card top-right
    b += f'  <rect class="card" x="480" y="24" width="600" height="388" rx="10"/>\n'
    b += f'  <text class="h" x="500" y="50">FROM THE PAPER (Goni &amp; Shameem, IJCSNS 2024)</text>\n'
    facts = [("ISP", "BTCL, handed over on fibre via a media converter", "Fig. 1"),
             ("Router", "Cisco 2901", "p. 144"),
             ("Proxy server", "Dell T320, Squid (CentOS 6.5 in text, RHEL 6.2 in figure)", "pp. 143–144"),
             ("Core switch", "Cisco 2960, managed, the LAN backbone", "p. 144"),
             ("Floor switches", "Switch 01 – Switch 18", "Fig. 1"),
             ("Floors", "Ground, 1st … 6th: “All Workstations”", "Fig. 1"),
             ("Computers", "“more than 90”", "p. 143"),
             ("Cabling", "Cat-6 UTP, RJ-45", "p. 144"),
             ("WAN subnet", "123.49.39.96/29 (mask 255.255.255.248)", "Fig. 1"),
             ("LAN subnet", "192.168.10.0/24, proxy at .1", "Fig. 1"),
             ("DNS", "203.112.194.243", "Fig. 1"),
             ("Why rebuilt", "old LAN kept interrupting the Internet", "p. 143")]
    for i, (k, v, p) in enumerate(facts):
        y = 80 + i * 26
        b += f'  <text class="sl" x="500" y="{y}" font-weight="700">{k}</text>\n'
        b += f'  <text class="tl" x="610" y="{y}" font-size="12">{v}</text>\n'
        b += f'  <text class="sl" x="1062" y="{y}" text-anchor="end">{p}</text>\n'
    b += line(500, 398, 530, 398, "fibre")
    b += f'  <text class="sl" x="536" y="402">fibre</text>\n'
    b += line(580, 398, 610, 398)
    b += f'  <text class="sl" x="616" y="402">copper (Cat-6)</text>\n'
    b += tag(720, 388, "single point of failure")
    svg("fig-documented", 1100, 780, b)


# ---------------------------------------------------------------------------
def fig_improved():
    b = ""
    b += cloud(500, 52, "Internet", "two providers, two cable paths")
    b += box("box", 150, 110, 210, 46, "ISP 1 · BTCL", "fibre + media converter")
    b += box("box", 640, 110, 210, 46, "ISP 2 · second provider", "separate cable route")
    b += line(420, 76, 300, 110, "fibre") + line(580, 76, 700, 110, "fibre")
    b += box("rt", 150, 190, 210, 50, "Router 1 · Cisco 2901", "kept from the paper · NAT")
    b += box("rt", 640, 190, 210, 50, "Router 2", "second edge router · NAT")
    b += line(255, 156, 255, 190, "fibre") + line(745, 156, 745, 190, "fibre")
    b += line(360, 215, 640, 215, "dash")
    b += f'  <text class="s" x="500" y="208">failover: tracked default routes</text>\n'
    b += box("core", 240, 300, 200, 56, "Core 1 · Layer 3 switch", "gateways for all VLANs", "@DHCP relay · STP root")
    b += box("core", 560, 300, 200, 56, "Core 2 · Layer 3 switch", "takes over if Core 1 fails", "@HSRP standby")
    b += line(440, 322, 560, 322) + line(440, 334, 560, 334)
    b += f'  <text class="s" x="500" y="352">2-link EtherChannel</text>\n'
    for rx in (255, 745):
        b += line(rx, 240, 340, 300, "thin") + line(rx, 240, 660, 300, "thin")
    b += f'  <text class="ip" x="776" y="276">4 × /30 links 10.10.255.0/28</text>\n'
    # servers
    b += box("srv", 800, 300, 180, 56, "Server VLAN 100", "proxy T320, DHCP/DNS,", "monitoring (off the path)")
    b += line(760, 328, 800, 328, "thin")
    # floors
    y0 = 430
    W = 128
    gap = 6
    x0 = (1000 - (7 * W + 6 * gap)) / 2
    for i, fl in enumerate(reversed(FLOOR_ORDER)):
        x = x0 + i * (W + gap)
        sws = switches_on(fl)
        pcs = sum(s["computers"] for s in sws)
        first, last = sws[0]["switch"], sws[-1]["switch"]
        b += f'  <rect class="sw" x="{x}" y="{y0}" width="{W}" height="96" rx="8"/>\n'
        b += f'  <text class="tb" x="{x + W / 2}" y="{y0 + 20}">{fl} floor</text>\n'
        b += f'  <text class="s" x="{x + W / 2}" y="{y0 + 38}">{first}–{last} ({len(sws)} switches)</text>\n'
        b += f'  <text class="s" x="{x + W / 2}" y="{y0 + 54}">{pcs} computers</text>\n'
        b += f'  <text class="s" x="{x + W / 2}" y="{y0 + 70}">2 Wi-Fi access points</text>\n'
        b += f'  <text class="ipm" x="{x + W / 2}" y="{y0 + 87}">VLAN {10 * (FLOOR_ORDER[::-1].index(fl) + 1)}</text>\n'
        cx = x + W / 2
        b += line(cx - 14, y0, 320, 356, "thin") + line(cx + 14, y0, 680, 356, "thin")
    b += f'  <text class="s" x="500" y="{y0 + 122}">every floor switch has two uplinks: one to each core (Cat-6 or fibre riser)</text>\n'
    # VLAN legend
    b += f'  <rect class="card" x="40" y="582" width="920" height="96" rx="10"/>\n'
    b += f'  <text class="h" x="60" y="606">VLANS AND SUBNETS (VLSM from 10.10.0.0/16)</text>\n'
    plan = DATA["vlsm_plan"]
    cols = 4
    for i, p in enumerate(plan):
        cx = 60 + (i % cols) * 228
        cy = 630 + (i // cols) * 18
        b += f'  <text class="ip" x="{cx}" y="{cy}">{p["vlan"]:>3} {p["name"]:<12} {p["subnet"]}</text>\n'
    b += tag(30, 20, "no single point of failure", "ok")
    svg("fig-improved", 1000, 700, b)


# ---------------------------------------------------------------------------
def fig_tree():
    b = ""
    chain = [("Internet", "net"), ("BTCL (ISP)", "box"), ("Media converter", "box"),
             ("Router · Cisco 2901", "rt"), ("Proxy · Dell T320", "srv"), ("Core · Cisco 2960", "core")]
    y = 24
    for i, (name, cls) in enumerate(chain):
        b += f'  <text class="sl" x="24" y="{y + 20}">depth {i}</text>\n'
        b += f'  <rect class="{cls}" x="470" y="{y}" width="180" height="30" rx="7"/>\n'
        b += f'  <text class="tb" x="560" y="{y + 20}">{name}</text>\n'
        if i:
            b += line(560, y - 16, 560, y)
        y += 46
    core_bottom = y - 16
    # switches
    sy = y + 70
    n = len(DATA["switches"])
    step = 52
    x0 = 560 - (n - 1) * step / 2
    b += f'  <text class="sl" x="24" y="{sy + 18}">depth 6</text>\n'
    b += f'  <text class="sl" x="24" y="{sy + 82}">depth 7</text>\n'
    prev_floor, start = None, None
    groups = []
    for i, s in enumerate(DATA["switches"]):
        x = x0 + i * step
        b += line(560, core_bottom, x, sy, "thin")
        b += f'  <rect class="sw" x="{x - 22}" y="{sy}" width="44" height="26" rx="5"/>\n'
        b += f'  <text class="t" x="{x}" y="{sy + 17}" font-size="11">{s["switch"]}</text>\n'
        b += line(x, sy + 26, x, sy + 56, "thin")
        b += f'  <rect class="pc" x="{x - 18}" y="{sy + 56}" width="36" height="40" rx="5"/>\n'
        b += f'  <text class="tb" x="{x}" y="{sy + 76}">{s["computers"]}</text>\n'
        b += f'  <text class="s" x="{x}" y="{sy + 90}" font-size="9">PCs</text>\n'
        if s["floor"] != prev_floor:
            if prev_floor:
                groups.append((prev_floor, start, x - step))
            prev_floor, start = s["floor"], x
    groups.append((prev_floor, start, x0 + (n - 1) * step))
    by = sy + 112
    for fl, a, z in groups:
        b += f'  <path class="thin" d="M{a - 20} {by} V{by + 8} H{z + 20} V{by}"/>\n'
        b += f'  <text class="s" x="{(a + z) / 2}" y="{by + 24}">{fl} floor</text>\n'
    b += f'  <text class="s" x="560" y="{by + 52}">Root at the top, leaves at the bottom: a tree (also called an extended or hierarchical star).</text>\n'
    b += f'  <text class="s" x="560" y="{by + 68}">Every computer reaches the Internet through exactly one path of 6 devices. Remove any node on that path and its whole subtree is cut off.</text>\n'
    svg("fig-tree", 1120, by + 86, b)


# ---------------------------------------------------------------------------
def fig_flow():
    b = ""
    L = 300  # main column centre

    def proc(y, h, *lines_, cls="proc", w=420, cx=L):
        s = f'  <rect class="{cls}" x="{cx - w / 2}" y="{y}" width="{w}" height="{h}" rx="{18 if cls == "term" else 6}"/>\n'
        top = y + h / 2 - 8 * (len(lines_) - 1) + 4
        for i, t in enumerate(lines_):
            s += f'  <text class="{"tb" if i == 0 else "s"}" x="{cx}" y="{top + 16 * i}">{t}</text>\n'
        return s

    def dec(y, text1, text2):
        hw, hh = 190, 46
        s = f'  <path class="dec" d="M{L} {y} L{L + hw} {y + hh} L{L} {y + 2 * hh} L{L - hw} {y + hh} Z"/>\n'
        s += f'  <text class="tb" x="{L}" y="{y + hh - 2}">{text1}</text>\n'
        s += f'  <text class="s" x="{L}" y="{y + hh + 14}">{text2}</text>\n'
        return s, y + 2 * hh, y + hh

    def arrow(x1, y1, x2, y2):
        return f'  <path class="arrow" d="M{x1} {y1} L{x2} {y2}"/>\n'

    def side(ymid, *lines_, cls="term"):
        return arrow(L + 190, ymid, 700, ymid) + proc(ymid - 30, 60, *lines_, cls=cls, w=260, cx=830)

    y = 20
    b += proc(y, 50, "A user on the 3rd floor opens a website", "PC 192.168.10.45 (example address)", cls="term")
    b += arrow(L, y + 50, L, y + 80); y += 80
    d, yb, ym = dec(y, "Is the destination in", "192.168.10.0/24 ?")
    b += d + side(ym, "Delivered inside the LAN", "ARP finds the MAC; floor switch", "→ core → other switch → PC")
    b += f'  <text class="yes" x="{L + 200}" y="{ym - 8}">YES</text>\n'
    b += arrow(L, yb, L, yb + 36) + f'  <text class="no" x="{L + 8}" y="{yb + 22}">NO</text>\n'
    y = yb + 36
    b += proc(y, 64, "Send it to the gateway 192.168.10.1", "frame: PC → floor switch → core 2960", "→ LAN card of the proxy server (Dell T320)")
    b += arrow(L, y + 64, L, y + 94); y += 94
    d, yb, ym = dec(y, "Is this user / PC", "allowed by the proxy?")
    b += d + side(ym, "Request refused", "Squid returns an error page", "nothing leaves the building", cls="dec")
    b += f'  <text class="no" x="{L + 200}" y="{ym - 8}">NO</text>\n'
    b += arrow(L, yb, L, yb + 36) + f'  <text class="yes" x="{L + 8}" y="{yb + 22}">YES</text>\n'
    y = yb + 36
    d, yb, ym = dec(y, "Is the page already", "in the Squid cache?")
    b += d + side(ym, "Answered from the cache", "fast, and uses no Internet", "bandwidth (the paper’s goal)")
    b += f'  <text class="yes" x="{L + 200}" y="{ym - 8}">YES</text>\n'
    b += arrow(L, yb, L, yb + 36) + f'  <text class="no" x="{L + 8}" y="{yb + 22}">NO</text>\n'
    y = yb + 36
    b += proc(y, 64, "Proxy fetches the page itself", "from its WAN card 123.49.39.100", "to its gateway 123.49.39.97 (router Gi0/1)")
    b += arrow(L, y + 64, L, y + 94); y += 94
    b += proc(y, 64, "Router 2901 forwards it to BTCL", "out of Gi0/0 123.49.52.41", "→ media converter → fibre → Internet")
    b += arrow(L, y + 64, L, y + 94); y += 94
    b += proc(y, 64, "The reply comes back the same way", "proxy keeps a copy in its cache", "and hands the page to the PC", cls="term")
    svg("fig-flow", 1000, y + 84, b)


# ---------------------------------------------------------------------------
def fig_topologies():
    b = ""
    PW, PH = 320, 230
    panels = ["Bus", "Ring", "Star", "Mesh", "Tree (hierarchical)", "Hybrid"]
    notes = ["one shared cable · a break splits it",
             "each node to two neighbours · one break: still works",
             "all to one central switch · the centre is critical",
             "every node to every other · costly, very resilient",
             "stars of stars · BAEC HQ is built like this",
             "mix of types · e.g. a redundant core + stars"]

    def n(x, y, cls="node", r=11):
        return f'  <circle class="{cls}" cx="{x}" cy="{y}" r="{r}"/>\n'

    for i, name in enumerate(panels):
        ox = 20 + (i % 3) * (PW + 10)
        oy = 20 + (i // 3) * (PH + 14)
        cls = "here" if i == 4 else "card"
        b += f'  <rect class="{cls}" x="{ox}" y="{oy}" width="{PW}" height="{PH}" rx="12"/>\n'
        b += f'  <text class="ptitle" x="{ox + PW / 2}" y="{oy + 26}">{name}</text>\n'
        b += f'  <text class="s" x="{ox + PW / 2}" y="{oy + PH - 14}">{notes[i]}</text>\n'
        cx, cy = ox + PW / 2, oy + 112
        if name == "Bus":
            b += line(ox + 30, cy, ox + PW - 30, cy, "link")
            for k in range(5):
                x = ox + 50 + k * 55
                yy = cy - 40 if k % 2 == 0 else cy + 40
                b += line(x, cy, x, yy, "thin") + n(x, yy)
        elif name == "Ring":
            pts = [(cx + 70 * math.cos(2 * math.pi * k / 6), cy + 62 * math.sin(2 * math.pi * k / 6)) for k in range(6)]
            for k in range(6):
                b += line(*pts[k], *pts[(k + 1) % 6], "link")
            for p in pts:
                b += n(*p)
        elif name == "Star":
            for k in range(6):
                a = 2 * math.pi * k / 6
                x, y = cx + 80 * math.cos(a), cy + 62 * math.sin(a)
                b += line(cx, cy, x, y, "link") + n(x, y)
            b += n(cx, cy, "hub", 15)
        elif name == "Mesh":
            pts = [(cx + 75 * math.cos(2 * math.pi * k / 5 - math.pi / 2), cy + 65 * math.sin(2 * math.pi * k / 5 - math.pi / 2)) for k in range(5)]
            for a in range(5):
                for c in range(a + 1, 5):
                    b += line(*pts[a], *pts[c], "thin")
            for p in pts:
                b += n(*p)
        elif name.startswith("Tree"):
            root = (cx, oy + 52)
            mids = [(cx - 90, cy), (cx, cy), (cx + 90, cy)]
            for m in mids:
                b += line(*root, *m, "link")
                for d in (-28, 0, 28):
                    leaf = (m[0] + d, cy + 62)
                    b += line(*m, *leaf, "thin") + n(*leaf, r=8)
                b += n(*m, "hub", 12)
            b += n(*root, "hub", 14)
        else:
            c1, c2 = (cx - 45, oy + 58), (cx + 45, oy + 58)
            mids = [(cx - 100, cy + 10), (cx, cy + 10), (cx + 100, cy + 10)]
            for m in mids:
                b += line(*c1, *m, "thin") + line(*c2, *m, "thin")
                for d in (-24, 24):
                    leaf = (m[0] + d, cy + 66)
                    b += line(*m, *leaf, "thin") + n(*leaf, r=8)
                b += n(*m, "hub", 11)
            b += line(*c1, *c2, "link") + n(*c1, "hub", 14) + n(*c2, "hub", 14)
    svg("fig-topologies", 1010, 2 * PH + 54, b)


if __name__ == "__main__":
    fig_documented()
    fig_improved()
    fig_tree()
    fig_flow()
    fig_topologies()
    print("figures drawn")
