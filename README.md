# The network topology of a real office building

A computer network course project by **Ishan**. It documents, analyses and redesigns the local area
network of the **Bangladesh Atomic Energy Commission (BAEC) Head Quarter** in Agargaon, Dhaka: seven
floors, more than 90 computers, 18 floor switches, one core switch, a proxy server and a router. The
network was built by BAEC's own engineers and published in a peer-reviewed paper:

> O. Goni and M. A. Shameem, *Design, Deployment and Implementation of Local Area Network (LAN) at BAEC
> Head Quarter*, IJCSNS International Journal of Computer Science and Network Security, vol. 24, no. 4,
> pp. 141–146, April 2024. [doi:10.22937/IJCSNS.2024.24.4.16](https://doi.org/10.22937/IJCSNS.2024.24.4.16) ·
> [Full text (PDF)](http://paper.ijcsns.org/07_book/202404/20240416.pdf)

**Website:** https://fahadjrdev.github.io/computer-network-topology/

**Report:** [PDF](downloads/BAEC-HQ-Computer-Network-Topology-Project.pdf) ·
[Word](downloads/BAEC-HQ-Computer-Network-Topology-Project.docx)

## What is in it

- The network as documented, redrawn, with every fact cited by page and every assumption labelled
- The device inventory: how many computers, switches and routers, and how they connect
- Topology classification (a tree / extended star), the six classic topologies, and a packet-flow chart
- The network printed as a tree by a short program
- IP addressing worked through (/29 WAN, /24 LAN) and a VLSM plan with one VLAN per floor
- A graph analysis (Python, NetworkX) that breaks each device in turn: 5 single points of failure,
  73.9 % of computers online on average after one failure, versus 0 and 96.2 % in the improved design
- An improved hierarchical design: two providers, two routers, two Layer 3 cores with HSRP, dual uplinks,
  Wi-Fi on every floor, and the proxy moved off the forwarding path
- A four-phase implementation plan, Cisco Packet Tracer configurations and the server setup
- A website with an interactive subnet calculator, a failure simulator, a viva Q&A with quiz mode and a cheat sheet

This is a desk study of a published paper. No BAEC system was contacted or tested, and nothing here
describes the network today.

## Layout

```
report/report.md         single source for the PDF, the DOCX and the website chapters
analysis/topology.py     graph model, failure analysis, VLSM plan, charts -> analysis/results.json
tools/draw_figures.py    topology diagrams, tree and flow chart (SVG)
tools/svg2png.py         PNG copies of the diagrams for the documents (headless Chrome or Edge)
tools/build_docs.py      report.md -> DOCX (pandoc) -> PDF (Microsoft Word)
tools/build_site.py      report.md -> the HTML pages
figures/                 all figures (SVG for the site, PNG for the documents)
assets/                  site stylesheet and script (no dependencies)
downloads/               the built PDF and DOCX
*.html                   the website (GitHub Pages serves the repository root)
```

## Rebuild

```
pip install pypandoc_binary python-docx networkx matplotlib
python analysis/topology.py
python tools/draw_figures.py
python tools/svg2png.py
python tools/build_docs.py      # the PDF step needs Microsoft Word on Windows
python tools/build_site.py
```
