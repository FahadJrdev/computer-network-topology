"""Build the explanation website from report/report.md.

  python tools/build_site.py

Chapter pages are rendered from the same Markdown as the DOCX and PDF, so the
site and the documents cannot drift apart. The start page, the Q&A and the
cheat sheet are written here by hand.
"""

import html
import json
import re
from pathlib import Path

import pypandoc

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "report" / "report.md"
DATA = json.loads((ROOT / "analysis" / "results.json").read_text(encoding="utf-8"))
RES = DATA["results"]
REPO = "https://github.com/FahadJrdev/computer-network-topology"
PDF = "downloads/BAEC-HQ-Computer-Network-Topology-Project.pdf"
DOCX = "downloads/BAEC-HQ-Computer-Network-Topology-Project.docx"
PAPER = "http://paper.ijcsns.org/07_book/202404/20240416.pdf"
DOI = "https://doi.org/10.22937/IJCSNS.2024.24.4.16"
BAEC = "https://baec.portal.gov.bd/"

HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} · BAEC HQ computer network project</title>
<meta name="description" content="{desc}">
<script>/* applied before first paint so the layout never jumps */
try{{var d=document.documentElement,s=localStorage,t=s.getItem("cnt.theme");
if(t==="dark"||t==="light")d.setAttribute("data-theme",t);
if(s.getItem("cnt.nav")==="collapsed")d.setAttribute("data-nav","collapsed");}}catch(e){{}}</script>
<link rel="stylesheet" href="assets/style.css">
</head>
<body data-page="{page}">
<a class="skip" href="#main">Skip to content</a>

<div class="topbar">
  <button class="btn btn-icon" type="button" data-menu aria-expanded="false" aria-label="Open navigation">☰</button>
  <span class="topbar-title">{title}</span>
  <button class="btn" type="button" data-theme-toggle></button>
</div>

<div class="shell">
  <aside class="sidebar"></aside>

  <main class="main" id="main">
    <div class="col">
"""

FOOT = f"""
      <div class="src-strip">
        <span class="lbl">Real data from</span>
        <a class="chip-src thesis" href="{PAPER}">📄 Goni &amp; Shameem, IJCSNS 2024 (PDF)</a>
        <a class="chip-src uni" href="{BAEC}">🏛 Bangladesh Atomic Energy Commission</a>
        <span class="break"></span>
        <span class="lbl">Get the project</span>
        <a class="chip-src pdf" href="{PDF}">⬇ PDF</a>
        <a class="chip-src docx" href="{DOCX}">⬇ Word (.docx)</a>
        <a class="chip-src gh" href="{REPO}">GitHub repository</a>
        <span class="disclaimer">The diagrams, analysis and improved design are this project's own work. This is a desk
        study of a published 2024 paper; no BAEC system was contacted, and nothing here describes the network today.</span>
      </div>
      <nav data-pagenav></nav>
    </div>
  </main>
</div>
<script src="assets/app.js"></script>
</body>
</html>
"""

DOWNLOADS = f"""
<div class="dl">
  <a class="dl-card pdf" href="{PDF}">
    <span class="ico">PDF</span><span class="k">Download the PDF</span><span class="v">Full report with all figures</span></a>
  <a class="dl-card docx" href="{DOCX}">
    <span class="ico">DOCX</span><span class="k">Download the Word file</span><span class="v">Editable report</span></a>
  <a class="dl-card gh" href="{REPO}">
    <span class="ico">GitHub</span><span class="k">View on GitHub</span><span class="v">Source, diagrams, Python analysis</span></a>
</div>
"""

SOURCES = f"""
      <div class="sources">
        <div class="src-card thesis">
          <span class="k">Where the real data comes from</span>
          <span class="t">Design, Deployment and Implementation of Local Area Network (LAN) at BAEC Head Quarter</span>
          <span class="d">By Osman Goni and Md. Abu Shameem, the BAEC network engineers who built it. IJCSNS
          International Journal of Computer Science and Network Security, vol. 24, no. 4, pp. 141–146, April 2024.
          DOI 10.22937/IJCSNS.2024.24.4.16.</span>
          <a class="go" href="{PAPER}">Read the paper (PDF) →</a>
        </div>
        <div class="src-card uni">
          <span class="k">The organisation</span>
          <span class="t">Bangladesh Atomic Energy Commission</span>
          <span class="d">Head Quarter: Paramanu Bhaban, E-12/A, Agargaon, Sher-e-Bangla Nagar, Dhaka-1207. The
          authors work in the Computer System and Network Division of BAEC's Institute of Computer Science.</span>
          <a class="go" href="{BAEC}">Visit baec.portal.gov.bd →</a>
        </div>
      </div>
"""

CHAPTERS = {
    "Background: network topology basics": ("background", "02 · The network", "Network topology basics", """
        <p>A network has two pictures. The <strong>physical</strong> one is the cables: which socket goes to
        which switch. The <strong>logical</strong> one is how data flows: which computers share a subnet and
        which device is the way out. This page gives the vocabulary for both: the six classic shapes (bus,
        ring, star, mesh, tree, hybrid), what each box in a network actually does, and the layered model
        that real buildings are designed with.</p>
        <p>Keep one idea in mind for the rest of the site: in a <strong>tree</strong>, everything below a
        device depends on that device. That one sentence explains most of what follows.</p>"""),
    "The organisation and its network as documented": ("organisation", "03 · The network", "BAEC Head Quarter, as documented", """
        <p>The Bangladesh Atomic Energy Commission is the country's largest scientific research
        organisation. Its Head Quarter at Agargaon, Dhaka, has seven floors of offices. In 2024 two of its own
        network engineers published how they rebuilt the building's network after the old one kept cutting
        off the Internet.</p>
        <p>Their diagram shows the whole chain: the provider BTCL, a media converter, a Cisco router, a proxy
        server, a Cisco core switch, eighteen floor switches and more than 90 computers. That paper is the
        only source for this page. Every fact carries its page number, and anything the paper does not say,
        such as how many switches are on each floor, is marked <strong>ASSUMED</strong>.</p>"""),
    "Topology analysis": ("analysis", "04 · Analysis", "Topology analysis", """
        <p>The BAEC network is a <strong>tree</strong>: the core switch is the centre of a star of floor
        switches, each floor switch is the centre of a smaller star of computers, and one chain of devices
        leads from the core up to the Internet. Logically it is one flat network, where every computer
        shares one subnet.</p>
        <p>This page follows a packet from a desk to the Internet in a flow chart, prints the network as a
        tree from a short program, and lists what is good and what is risky about the design. The biggest
        risk: five devices in a row, each the only way out.</p>"""),
    "IP addressing and subnetting": ("addressing", "05 · Analysis", "IP addressing and subnetting", """
        <p>The paper's diagram contains real addresses, which makes it a good subnetting exercise. The
        router-to-server link is a <strong>/29</strong>: 8 addresses, 6 usable, 2 used. The office LAN is a
        <strong>/24</strong>: 254 usable addresses for about 92 computers.</p>
        <p>The /24 is big enough. The problem is that it is <strong>one</strong> network for seven floors.
        The improved design splits it into one VLAN per floor plus Wi-Fi, servers and management, using VLSM
        so each subnet is just the right size. Try any of the subnets in the calculator below.</p>"""),
    "Improved design": ("redesign", "06 · The improved design", "Improved design", """
        <p>The improved design keeps the cables, the Cisco 2901 router and the Dell T320 proxy. What changes
        is the shape at the top. Instead of one chain, there are two of everything that everybody depends on:
        two Internet providers, two routers and two core switches, and every floor switch is cabled to both
        cores.</p>
        <p>The proxy server moves to the side, so it still caches web pages but no longer has to be working
        for the building to stay online. Each floor gets its own VLAN, and Wi-Fi arrives on every floor,
        which the paper itself listed as future work.</p>"""),
    "Implementation plan": ("plan", "07 · The improved design", "Implementation plan", """
        <p>A government office buys equipment through yearly budgets and tenders, so the design is delivered
        in four phases. Each one leaves the network working, and better than before.</p>
        <p>Phase 0 costs almost nothing: label, document, back up and monitor what already exists. Phase 1
        removes the most likely failure, the server in the path. Phase 2 removes every remaining single point
        of failure. Phase 3 adds Wi-Fi and replaces old equipment.</p>"""),
    "Evaluation": ("evaluation", "09 · Results", "Failure evaluation", f"""
        <p>To compare the two designs fairly, both are turned into a graph: boxes are devices and lines are
        cables. A short Python program breaks one device at a time and counts how many of the 92 computers
        can still reach the Internet.</p>
        <p>In the network as documented, five different devices can each disconnect every computer, and on
        average {RES['documented']['mean_percent_after_single_failure']} % stay online after one failure. In
        the improved design no device does that, and the average is
        {RES['improved']['mean_percent_after_single_failure']} %. Try it yourself in the simulator below.</p>"""),
    "Conclusion": ("conclusion", "10 · Results", "Conclusion and references", """
        <p>The short version: a well-cabled, working network had five boxes in a row that each could take the
        whole building offline. Doubling the few devices at the top, and moving the server aside, removes
        every one of them.</p>
        <p>The four lessons at the end are the ones worth saying out loud in a viva: topology decides what a
        failure does, physical and logical topology are different pictures, sources must be read critically,
        and a design has to fit the budget.</p>"""),
}

LAB = ("lab", "08 · The improved design", "Lab and device configurations", """
        <p>Appendix A rebuilds the improved design in Cisco Packet Tracer, which most networking courses use:
        two edge routers, two Layer 3 core switches with HSRP and an EtherChannel, floor switches with two
        uplinks, and a DHCP server with one pool per VLAN.</p>
        <p>Appendix B shows the documented proxy server's network setup in the CentOS style the paper
        describes, a minimal Squid configuration, the proxy auto-config file that takes it off the critical
        path, and the Windows commands for checking a workstation.</p>""")

CALC = """
      <div class="calc" data-subnet-calc>
        <p class="calc-title">Subnet calculator</p>
        <div class="calc-row">
          <input class="search" data-calc-in type="text" value="123.49.39.100/29" aria-label="IP address with prefix, for example 192.168.10.0/24" spellcheck="false">
          <button class="btn" type="button" data-calc-go>Calculate</button>
        </div>
        <div class="calc-presets">
          <span>Try:</span>
          <button class="chip" type="button" data-calc-preset="123.49.39.100/29">WAN /29</button>
          <button class="chip" type="button" data-calc-preset="192.168.10.1/24">LAN /24</button>
          <button class="chip" type="button" data-calc-preset="10.10.2.33/27">3rd floor /27</button>
          <button class="chip" type="button" data-calc-preset="10.10.1.129/26">MGMT /26</button>
          <button class="chip" type="button" data-calc-preset="10.10.255.1/30">Router link /30</button>
        </div>
        <dl class="kv calc-out" data-calc-out></dl>
      </div>
"""


def failsim_html():
    designs = {}
    for key, label in (("documented", "As documented"), ("documented_chain", "Documented, chained floors"),
                       ("improved", "Improved design")):
        designs[key] = {"label": label, "total": DATA["total_computers"],
                        "failures": {f["device"]: f["pcs_cut_off"] for f in RES[key]["failures"]}}
    return f"""
      <div class="sim" data-failsim>
        <p class="calc-title">Failure simulator</p>
        <p class="sim-help">Pick a design, then click a device to break it. The bar shows how many of the
        {DATA['total_computers']} computers can still reach the Internet. These are the program's real results.</p>
        <div class="sim-tabs" data-sim-tabs></div>
        <div class="sim-devs" data-sim-devs></div>
        <div class="sim-meter"><div class="sim-fill" data-sim-fill></div></div>
        <p class="sim-read" data-sim-read>Click a device.</p>
      </div>
<script>window.FAILSIM = {json.dumps(designs)};</script>
"""


EXTRA = {"addressing": CALC, "evaluation": None}


def plain(label, body):
    return f"""
      <section class="plain">
        <p class="plain-label">{label}</p>{body}
      </section>
"""


PAGES = {"1": "index.html", "2": "background.html", "3": "organisation.html", "4": "analysis.html",
         "5": "addressing.html", "6": "redesign.html", "7": "plan.html", "8": "evaluation.html",
         "9": "conclusion.html"}


def md_to_html(md):
    out = pypandoc.convert_text(md, "html5", format="markdown", extra_args=["--wrap=none"])
    out = re.sub(r"<table\b([^>]*)>", r'<div class="tw"><table\1>', out)
    out = re.sub(r"</table>", "</table></div>", out)
    out = re.sub(r"<figure>", '<figure class="fig">', out)
    out = re.sub(r'src="\.\./figures/([\w-]+)\.png"', r'src="figures/\1.svg"', out)
    out = re.sub(r"<figcaption>(<p>)?Figure (\d+)\. ", r'<figcaption>\1<span class="fig-n">Figure \2</span>', out)
    out = re.sub(r"Chapter (\d)\b", lambda m: f'<a href="{PAGES[m.group(1)]}">Chapter {m.group(1)}</a>', out)
    out = re.sub(r"Appendix ([AB])\b(?![^<]*</h)", r'<a href="lab.html">Appendix \1</a>', out)
    return out


def split_chapters(md):
    body = re.sub(r"\A---\n.*?\n---\n", "", md, flags=re.S)
    parts = re.split(r"^# (.+)$", body, flags=re.M)
    chapters = []
    for i in range(1, len(parts), 2):
        title = re.sub(r"\s*\{-\}\s*$", "", parts[i]).strip()
        chapters.append((title, parts[i + 1]))
    return chapters


NEW_TAB = re.compile(r'<a ((?:(?!target=)[^>])*?href="(?:https?://|downloads/)[^"]+"(?:(?!target=)[^>])*)>')


def write(name, title, desc, inner):
    inner = NEW_TAB.sub(r'<a \1 target="_blank" rel="noopener">', inner)
    page = name.replace(".html", "")
    foot = NEW_TAB.sub(r'<a \1 target="_blank" rel="noopener">', FOOT)
    (ROOT / name).write_text(HEAD.format(title=html.escape(title), desc=html.escape(desc), page=page) + inner + foot,
                             encoding="utf-8")


def chapter_page(slug, eyebrow, title, blurb, md):
    extra = failsim_html() if slug == "evaluation" else EXTRA.get(slug) or ""
    inner = f"""
      <p class="eyebrow">{eyebrow}</p>
      <h1>{title}</h1>
{plain("In plain words", blurb)}
{SOURCES if slug == "organisation" else ""}{extra}
      <div class="chapter">
{md_to_html(md)}
      </div>
"""
    write(f"{slug}.html", title, f"{title}: BAEC Head Quarter computer network topology project.", inner)


def abstract(md):
    m = re.search(r"abstract: \|\n((?:  .*\n|\n)+?)---", md)
    paras = [p.strip() for p in m.group(1).split("\n\n") if p.strip()]
    return "".join(
        f"<p>{pypandoc.convert_text(' '.join(l.strip() for l in p.splitlines()), 'html5', format='markdown')[3:-5]}</p>"
        for p in paras)


def index_page(intro_md):
    d, i = RES["documented"], RES["improved"]
    inner = f"""
      <p class="eyebrow">00 · Orientation</p>
      <h1>How a real office building's computers are connected.</h1>
      <p class="lede">
        This project takes the computer network of the <strong>Bangladesh Atomic Energy Commission Head
        Quarter</strong> in Dhaka (seven floors, more than 90 computers) as published by the engineers who
        built it. It counts every computer, switch and router, shows how they are connected, explains the
        topology and the IP addressing, finds the weak points, and designs an improved network.
      </p>
{SOURCES}{DOWNLOADS}
      <figure class="fig">
        <img src="figures/fig-documented.svg" alt="The BAEC Head Quarter LAN as documented: Internet, BTCL, media converter, Cisco 2901 router, Dell T320 proxy, Cisco 2960 core switch, 18 floor switches on seven floors">
        <figcaption><span class="fig-n">The network as documented</span>From the Internet down to the desks:
        BTCL fibre, media converter, Cisco 2901 router, Dell T320 proxy server, Cisco 2960 core switch, 18 floor
        switches, 92 computers on 7 floors. The improved design is on the <a href="redesign.html">redesign page</a>.</figcaption>
      </figure>
{plain("In plain words: what this project did", '''
        <p>Your teacher's question was simple: in a real office, how many computers are there, how many
        switches and routers, and how is everything connected? This project answers it for a real building,
        using a paper published in 2024 by the two BAEC engineers who designed and installed the network.</p>
        <p>Their diagram shows the path from the Internet to every desk. The provider (BTCL) brings fibre into
        the building. A media converter turns it into normal Ethernet. A Cisco router connects BAEC to the
        provider. A proxy server sits behind the router, saving bandwidth and controlling who can browse. A
        Cisco core switch connects to 18 floor switches, and those connect the computers on seven floors.</p>
        <p>The project redraws that network, names its topology (a <strong>tree</strong>), follows a packet
        through it, works out its IP subnets, and then asks: what happens when one box breaks? A short Python
        program answers with numbers. Finally it designs a better network the organisation could build in
        affordable steps, and proves with the same program that it is better.</p>
        <p class="aside">Every page opens with a section like this one. Read those first, in order, and you
        have the whole project in about fifteen minutes. The details are underneath.</p>''')}
      <div class="grid grid-3">
        <div class="card stat"><span class="k">Organisation</span><span class="v">BAEC Head Quarter, Agargaon, Dhaka</span></div>
        <div class="card stat"><span class="k">Source</span><span class="v">Goni &amp; Shameem, IJCSNS, 2024</span></div>
        <div class="card stat"><span class="k">Computers · floors</span><span class="v">90+ (92 modelled) · 7 floors</span></div>
        <div class="card stat"><span class="k">Network devices</span><span class="v">1 router · 1 proxy · 1 core · 18 floor switches</span></div>
        <div class="card stat"><span class="k">Topology</span><span class="v">Tree (extended star), one flat /24</span></div>
        <div class="card stat"><span class="k">Online after one failure (average)</span><span class="v">{d['mean_percent_after_single_failure']} % → {i['mean_percent_after_single_failure']} %</span></div>
      </div>

      <h2>The project in one paragraph</h2>
      <div class="chapter">{abstract(SRC.read_text(encoding="utf-8"))}</div>

      <h2>How to read this site</h2>
      <ol>
        <li><a href="background.html">02</a> and <a href="organisation.html">03</a>: topology basics, and the real network being studied.</li>
        <li><a href="analysis.html">04</a> and <a href="addressing.html">05</a>: what kind of topology it is, how packets flow, and its IP addressing.</li>
        <li><a href="redesign.html">06</a> to <a href="lab.html">08</a>: the improved design, the rollout plan and the device configurations.</li>
        <li><a href="evaluation.html">09</a> and <a href="conclusion.html">10</a>: the measured results and the conclusions.</li>
        <li><a href="qa.html">11</a> and <a href="cheatsheet.html">12</a>: practice questions for the presentation or viva, and a one-page summary.</li>
      </ol>

      <h2>Introduction</h2>
      <div class="chapter">{md_to_html(re.sub(r"^## ", "### ", intro_md, flags=re.M))}</div>
"""
    write("index.html", "Start here",
          "A computer network course project: the real topology of the BAEC Head Quarter LAN in Dhaka, analysed and redesigned.",
          inner)


def report_page(chapters):
    rows = "".join(
        f'<tr><td>{n}</td><td><a href="{CHAPTERS[t][0] if t in CHAPTERS else "index"}.html">{html.escape(t)}</a></td></tr>'
        for n, (t, _) in enumerate(chapters[:9], start=1)
    )
    inner = f"""
      <p class="eyebrow">01 · Orientation</p>
      <h1>The report and downloads</h1>
      <p class="lede">The full report is available as PDF and Word. Its chapters are also the pages of this
      site, rendered from the same source file, so what you read here is word for word what you submit.</p>
      {DOWNLOADS}
      <h2>Sources</h2>
{SOURCES}
{plain("In plain words: how the report is organised", '''
        <p>The report follows the order a network engineer follows when taking over a building: learn the
        vocabulary, document what exists, analyse its topology and addressing, design something better, plan
        the rollout, and then prove the new design is better. Two appendices hold the lab configurations and
        the server setup.</p>
        <p>Throughout, two kinds of statement are kept apart. Facts about BAEC come from the paper and carry
        its page number. Anything the paper does not say is marked <strong>ASSUMED</strong>, with the reason.
        That separation is what makes the work defensible.</p>''')}
      <h2>Chapters</h2>
      <div class="tw"><table><thead><tr><th>#</th><th>Chapter</th></tr></thead><tbody>{rows}
        <tr><td>A, B</td><td><a href="lab.html">Appendices: Packet Tracer lab and server configuration</a></td></tr>
      </tbody></table></div>

      <h2>Figures</h2>
      <div class="fig-pair">
        <figure class="fig"><img src="figures/fig-tree.svg" alt="The network as a tree"><figcaption><span class="fig-n">Tree</span>The network as a tree, depth 0 to 7.</figcaption></figure>
        <figure class="fig"><img src="figures/fig-devices.svg" alt="Donut chart of the device mix"><figcaption><span class="fig-n">Device mix</span>92 computers and 22 network devices.</figcaption></figure>
      </div>

      <h2>Reproduce everything</h2>
      <pre><code>git clone {REPO}
cd computer-network-topology
pip install pypandoc_binary python-docx networkx matplotlib
python analysis/topology.py       # graph analysis, VLSM plan and the charts
python tools/draw_figures.py      # topology diagrams (SVG)
python tools/svg2png.py           # PNG copies for the report (needs Chrome or Edge)
python tools/build_docs.py        # DOCX and PDF (PDF needs Microsoft Word)
python tools/build_site.py        # this website</code></pre>
"""
    write("report.html", "The report and downloads", "Download the report as PDF or Word, and see how it is organised.",
          inner)


D, I, C = RES["documented"], RES["improved"], RES["documented_chain"]

QA = [
    ("Opening questions", [
        ("Tell me about your project.",
         "I took the real LAN of the Bangladesh Atomic Energy Commission Head Quarter in Dhaka, as published in 2024 by the engineers who built it, documented every device and connection, analysed its topology and addressing, and designed an improved network whose resilience I measured with a graph program.",
         f"<p>Then stop and let them steer. If they want more: 92 computers on 7 floors, 18 floor switches, one core switch, a proxy server and a router; a tree topology; five single points of failure; and the headline number, computers online after one failure going from {D['mean_percent_after_single_failure']} % to {I['mean_percent_after_single_failure']} % on average.</p>",
         ["opening", "summary"]),
        ("Why a real organisation instead of an invented one?",
         "Because the question was how a real office is connected, and a real network comes with real constraints and real numbers that an invented one would let me choose.",
         "<p>The paper gave me real equipment (a Cisco 2901, a Cisco 2960, a Dell T320), real addresses, a real reason for the redesign (Internet outages) and real gaps that I had to handle honestly, such as the per-floor counts.</p>",
         ["opening", "motivation"]),
        ("Where does your data come from, and how reliable is it?",
         "From a peer-reviewed 2024 IJCSNS paper by Osman Goni and Md. Abu Shameem, BAEC network engineers who designed and deployed this LAN themselves.",
         "<p>Every fact carries the paper's page number. Where the paper is silent, I wrote ASSUMED and gave the reason. I also found one inconsistency in it: the text says CentOS 6.5 and the figure says Red Hat Enterprise Linux 6.2 for the same server.</p>",
         ["method", "honesty"]),
        ("Is it ethical to analyse a real organisation's network?",
         "Yes, in this form: the source is a published paper, I only use what it publishes, and I never contacted, scanned or tested any BAEC system.",
         "<p>The public IP addresses appear in the paper's own figure; I repeat them only to explain subnetting. The site says clearly that it describes the network as published, not as it is today.</p>",
         ["ethics"]),
    ]),
    ("Topology", [
        ("What is the topology of the BAEC network?",
         "Physically a tree (an extended or hierarchical star): the core switch is the centre of a star of 18 floor switches, each of which is the centre of a star of computers, with one chain of devices above the core leading to the Internet.",
         "<p>Logically it is one flat network: one subnet, 192.168.10.0/24, and one broadcast domain for all seven floors.</p>",
         ["topology", "core"]),
        ("What is the difference between a star and a tree?",
         "A star has one central device with every node cabled to it; a tree is stars connected in layers, so a central device can itself be a node in a bigger star.",
         "<p>In a tree, each node depends on everything between it and the root. That is why a failure high in the tree cuts off a whole subtree.</p>",
         ["topology", "high-frequency"]),
        ("How many links would a full mesh of the 92 computers need?",
         "n(n − 1)/2 = 92 × 91 / 2 = 4,186 links, which is why nobody meshes computers; meshes are used only for the few devices in the core.",
         "", ["topology", "maths"]),
        ("What is a single point of failure, and where are they here?",
         "A device whose failure alone stops the service. Here there are five on the main chain: the BTCL link, the media converter, the router, the proxy server and the core switch.",
         "<p>In graph terms these are articulation points: removing any one of them splits the graph into two parts, one of which contains the Internet and none of the computers.</p>",
         ["topology", "core"]),
        ("Why is the proxy server a particular problem?",
         "Because it is in the forwarding path as the LAN's gateway, and a server is more likely to stop than a router or switch: disks fail, updates need reboots, caches fill up.",
         "<p>In the improved design it moves into the server VLAN. Browsers use a PAC file that says \"use the proxy, and if it does not answer, go direct\", so it keeps its caching and access-control job without being critical.</p>",
         ["design", "core"]),
    ]),
    ("Devices and layers", [
        ("What does the media converter do?",
         "It converts the provider's fibre-optic signal into copper Ethernet that the router's port accepts. It works at Layer 1, the physical layer.",
         "", ["devices"]),
        ("What is the difference between a switch and a router?",
         "A switch forwards frames inside one network by MAC address (Layer 2); a router forwards packets between networks by IP address (Layer 3).",
         "<p>A Layer 3 switch does both, which is why the improved design uses two of them as the core: they switch within each VLAN and route between VLANs.</p>",
         ["devices", "high-frequency"]),
        ("How does a packet get from a desk to the Internet in the documented network?",
         "PC → floor switch → core 2960 → proxy server (gateway 192.168.10.1) → router 2901 → media converter → BTCL.",
         "<p>Between two desks in the building no router is involved: both are in 192.168.10.0/24, so ARP finds the MAC address and the switches deliver the frame.</p>",
         ["flow", "core"]),
    ]),
    ("Addressing", [
        ("How many usable addresses does 123.49.39.96/29 have, and which are used?",
         "Eight addresses, six usable (.97 to .102). The router uses .97 and the proxy .100; .96 is the network and .103 the broadcast.",
         "<p>Mask 255.255.255.248 means 29 one-bits; 2^(32−29) = 8. Blocks of 8 start at multiples of 8, so .100 belongs to .96–.103.</p>",
         ["addressing", "high-frequency"]),
        ("Is the /24 big enough for 92 computers?",
         "Yes: 254 usable addresses, so it is 36.2 % used. Its problem is not size but that it is one flat broadcast domain for the whole building.",
         "", ["addressing"]),
        ("What is VLSM and why use it?",
         "Variable-length subnet masking gives each network a block sized to its need instead of one size for all; you allocate the largest need first so blocks never overlap.",
         "<p>Example: a floor needs 20 hosts; 20 + 2 = 22 addresses, so the next power of two is 32, a /27 with 30 usable. Staff Wi-Fi needs 180, so a /24.</p>",
         ["addressing", "core"]),
        ("Why private 10.10.0.0/16 addresses inside?",
         "Because RFC 1918 private ranges are free, not routable on the Internet, and the routers translate them (NAT) to the public address on the way out.",
         "", ["addressing"]),
    ]),
    ("The improved design", [
        ("Why a collapsed core instead of three layers?",
         "Because it is one building of seven floors: two core switches can also do the distribution job, and a third layer would add cost and failure points without adding paths.",
         "", ["design"]),
        ("What does HSRP do?",
         "It lets two core switches share one virtual gateway address per VLAN: Core 1 answers normally, and Core 2 takes over the same address within seconds if Core 1 fails, so PCs never change their gateway setting.",
         "", ["design", "high-frequency"]),
        ("Two uplinks per floor switch create a loop. How is that safe?",
         "Rapid spanning tree blocks one uplink in normal operation and unblocks it in about a second if the other fails. Core 1 is the root so the active path is predictable.",
         "<p>PortFast and BPDU guard on desk ports stop a user's stray switch or cable from disturbing the tree.</p>",
         ["design", "layer2"]),
        ("How does the building fail over to the second provider?",
         "Each core has a default route to Router 1 and a floating default route to Router 2 with a higher administrative distance; when the path through Router 1 disappears, the backup route is used.",
         "<p>On real equipment I add IP SLA tracking so a failure inside the provider, beyond the router, is also detected.</p>",
         ["design", "routing"]),
        ("With almost no budget, what would you do first?",
         "Phase 0: label and document every cable and switch, back up the configurations, keep a configured spare floor switch, and set up monitoring. Then phase 1: take the proxy out of the path.",
         "", ["plan"]),
    ]),
    ("Analysis and results", [
        ("Explain your failure analysis.",
         "Each network is a graph of devices and cables. The program removes one device at a time and counts the computers that can still reach the Internet.",
         f"<p>Results: on average {D['mean_percent_after_single_failure']} % of computers stay online after one failure in the documented network, {C['mean_percent_after_single_failure']} % if floor switches are chained, and {I['mean_percent_after_single_failure']} % in the improved design. Devices that disconnect everyone: 5, 5 and 0.</p>",
         ["analysis", "core"]),
        ("Your per-floor numbers are assumed. Does that break the result?",
         "No. The five building-wide failures are on the chain above the core and do not depend on the floor split at all; the assumption only changes the small numbers for single floor switches.",
         "<p>I tested the other common wiring, switches chained on each floor, and the conclusion did not change.</p>",
         ["analysis", "honesty"]),
        ("What are the limitations?",
         "Devices are modelled as up or down only; link speed, overload and power cuts are not modelled; and the improved design assumes browsers fall back to direct access when the proxy is down.",
         "", ["analysis", "honesty"]),
        ("What would you do with more time?",
         "Visit the building with permission to record the real switch models and per-floor counts, add link speeds to the model, and plan Wi-Fi coverage with a site survey.",
         "", ["future"]),
    ]),
]


def qa_page():
    blocks = []
    n = 0
    for sec, items in QA:
        blocks.append(f'      <h2 data-qa-sec>{sec}</h2>\n')
        for q, short, body, tags in items:
            n += 1
            tag_html = "".join(f'<span class="tag">{t}</span>' for t in tags)
            blocks.append(f"""      <article class="qa" id="q{n:02d}">
        <div class="qa-head"><span class="qa-id">Q{n:02d}</span>
          <h3 class="qa-q">{q}</h3>
          <input class="qa-done" type="checkbox" aria-label="Mark reviewed"></div>
        <div class="qa-body">
          <p class="qa-short">{short}</p>
          {body}
        </div>
        <div class="qa-tags">{tag_html}</div>
      </article>
""")
    inner = f"""
      <p class="eyebrow">11 · The viva</p>
      <h1>Q&amp;A: defend the project</h1>
      <p class="lede">Every answer opens with a <strong>bold one-sentence version</strong>. That is what you
      say. The paragraphs beneath are for when they push. Turn on <strong>Quiz mode</strong> and answer out
      loud before revealing.</p>
{plain("In plain words: what is being tested", '''
        <p>When an examiner asks about your project they are not checking that you remember it. They are
        checking whether you <strong>understand why the network is shaped the way it is</strong> and what
        would happen if it were shaped differently.</p>
        <h3>Three habits worth more than any single answer</h3>
        <ul>
          <li><strong>Say the short version, then stop.</strong> Let them ask the next thing.</li>
          <li><strong>Give numbers.</strong> "Five single points of failure, 73.9 % to 96.2 %" beats "more reliable".</li>
          <li><strong>Volunteer the limits.</strong> Saying "the per-floor split is assumed, here is what depends on
          it" makes everything else you say more credible.</li>
        </ul>''')}
      <div class="qa-toolbar">
        <input class="search" data-search type="search" placeholder="Filter questions…" aria-label="Filter questions">
        <button class="btn" type="button" data-quiz>Quiz mode</button>
        <button class="btn" type="button" data-reveal-all>Reveal all</button>
        <span class="counter" data-counter></span>
      </div>
{''.join(blocks)}"""
    write("qa.html", "Q&A: defend the project", "Practice questions and answers for presenting the computer network project.", inner)


def cheatsheet_page():
    vlans = "".join(f"<tr><td>{p['vlan']}</td><td>{p['name']}</td><td>{p['subnet']}</td><td>{p['usable']}</td><td>{p['gateway']}</td></tr>"
                    for p in DATA["vlsm_plan"])
    inner = f"""
      <p class="eyebrow">12 · The viva</p>
      <h1>Cheat sheet</h1>
      <p class="lede">Everything worth remembering, on one page. Print it.</p>

      <h2>The source</h2>
      <dl class="kv">
        <dt>Paper</dt><dd>O. Goni &amp; M. A. Shameem, <em>Design, Deployment and Implementation of LAN at BAEC Head Quarter</em>, IJCSNS 24(4), pp. 141–146, April 2024</dd>
        <dt>Organisation</dt><dd>Bangladesh Atomic Energy Commission, Head Quarter, Agargaon, Dhaka; 7 floors</dd>
        <dt>Why rebuilt</dt><dd>The old LAN kept interrupting the Internet (p. 143)</dd>
        <dt>Chain</dt><dd>Internet (BTCL) → media converter → Cisco 2901 → Dell T320 proxy (Squid) → Cisco 2960 core → 18 floor switches → 90+ computers</dd>
        <dt>Cable</dt><dd>Cat-6 UTP, RJ-45 (p. 144); fibre from the provider</dd>
      </dl>

      <h2>Addresses from the paper</h2>
      <div class="tw"><table><thead><tr><th>Where</th><th>Address</th><th>Note</th></tr></thead><tbody>
        <tr><td>BTCL side</td><td>123.49.52.42</td><td>link mask not shown (/30 ASSUMED)</td></tr>
        <tr><td>Router Gi0/0</td><td>123.49.52.41</td><td>to the provider</td></tr>
        <tr><td>Router Gi0/1</td><td>123.49.39.97</td><td>gateway of the /29</td></tr>
        <tr><td>Proxy WAN</td><td>123.49.39.100 /29</td><td>8 addresses, 6 usable, .96 network, .103 broadcast</td></tr>
        <tr><td>Proxy LAN</td><td>192.168.10.1 /24</td><td>254 usable; 92 used = 36.2 %</td></tr>
        <tr><td>DNS</td><td>203.112.194.243</td><td>from Figure 1</td></tr>
      </tbody></table></div>

      <h2>Seven weaknesses</h2>
      <div class="tw"><table><thead><tr><th>#</th><th>Weakness</th><th>Fix</th></tr></thead><tbody>
        <tr><td>N1</td><td>Five single points of failure</td><td>Two providers, two routers, two cores, dual uplinks</td></tr>
        <tr><td>N2</td><td>Proxy server in the forwarding path</td><td>Server VLAN + PAC file with DIRECT fallback</td></tr>
        <tr><td>N3</td><td>One flat /24 for seven floors</td><td>One VLAN per floor, VLSM</td></tr>
        <tr><td>N4</td><td>No Wi-Fi</td><td>2 APs per floor, staff + guest VLANs</td></tr>
        <tr><td>N5</td><td>CentOS 6 (EOL 2020), 2901 (no fixes since 2020)</td><td>Upgrade OS; replace router in phase 3</td></tr>
        <tr><td>N6</td><td>Floor switch models unknown, maybe unmanaged</td><td>Document; managed PoE switches</td></tr>
        <tr><td>N7</td><td>No monitoring</td><td>SNMP monitoring server</td></tr>
      </tbody></table></div>

      <h2>VLSM plan (10.10.0.0/16)</h2>
      <div class="tw"><table><thead><tr><th>VLAN</th><th>Name</th><th>Subnet</th><th>Usable</th><th>Gateway</th></tr></thead><tbody>{vlans}
      </tbody></table></div>

      <h2>The numbers</h2>
      <div class="grid grid-3">
        <div class="card stat"><span class="k">As documented</span><span class="v">{D['mean_percent_after_single_failure']} % average · 5 devices cut everyone</span></div>
        <div class="card stat"><span class="k">Documented, chained floors</span><span class="v">{C['mean_percent_after_single_failure']} % average · 5 devices cut everyone</span></div>
        <div class="card stat"><span class="k">Improved design</span><span class="v">{I['mean_percent_after_single_failure']} % average · worst case 6 computers</span></div>
      </div>

      <h2>Formulas</h2>
      <ul>
        <li>Addresses in a /n block: 2<sup>32−n</sup>; usable hosts: 2<sup>32−n</sup> − 2</li>
        <li>Full mesh links: n(n − 1)/2</li>
        <li>Pick a VLSM block: smallest power of two ≥ hosts + 2</li>
      </ul>

      <h2>Four lessons</h2>
      <ol>
        <li>Topology decides what a failure does.</li>
        <li>Physical and logical topology are different pictures.</li>
        <li>Read sources critically: two operating systems for one server.</li>
        <li>Design within the budget; phase the work.</li>
      </ol>
"""
    write("cheatsheet.html", "Cheat sheet", "One-page summary of the computer network topology project.", inner)


def main():
    md = SRC.read_text(encoding="utf-8")
    chapters = split_chapters(md)
    by_title = dict(chapters)
    index_page(by_title["Introduction"])
    report_page(chapters)
    for title, (slug, eyebrow, page_title, blurb) in CHAPTERS.items():
        body = by_title[title]
        if title == "Conclusion":
            body += "\n## References\n" + by_title["References"]
        chapter_page(slug, eyebrow, page_title, blurb, body)
    a = "Appendix A: Lab configuration (Cisco Packet Tracer)"
    b = "Appendix B: Server and host configuration"
    lab_md = f"\n## {a}\n" + by_title[a].replace("\n## ", "\n### ") + f"\n## {b}\n" + by_title[b].replace("\n## ", "\n### ")
    chapter_page(*LAB, lab_md)
    qa_page()
    cheatsheet_page()
    print("site built")


if __name__ == "__main__":
    main()
