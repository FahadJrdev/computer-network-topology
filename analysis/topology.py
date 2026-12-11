"""Topology analysis of the BAEC Head Quarter LAN, Dhaka.

Source of the as-documented network:
  O. Goni and M. A. Shameem, "Design, Deployment and Implementation of Local
  Area Network (LAN) at BAEC Head Quarter", IJCSNS, vol. 24, no. 4,
  pp. 141-146, April 2024. doi:10.22937/IJCSNS.2024.24.4.16

What the paper states (Figure 1, p. 143, and pp. 143-144):
  Internet (BTCL) -> media converter -> Cisco 2901 router -> Dell T320 proxy
  server (two network cards) -> Cisco 2960 core switch -> floor LAN switches
  "Switch 01 - Switch 18" -> workstations on seven floors (Ground to Sixth),
  "more than 90 computers".

What the paper does NOT state, and this script ASSUMES:
  * how the 18 floor switches are spread over the seven floors,
  * how the 90+ computers are spread over the floors (92 is used),
  * that every floor switch has its own uplink to the core switch.
  The daisy-chain variant shows how much that last assumption matters.

Designs compared:
  documented        the network as drawn in the paper (star uplinks, ASSUMED)
  documented_chain  same, but switches on a floor chained one after another
  improved          this project's redesign: two ISPs, two edge routers,
                    two core switches, every floor switch dual-homed, and the
                    proxy moved off the forwarding path

Every infrastructure device is failed in turn and the script counts the
computers that can still reach the Internet.

Run:   python analysis/topology.py
Needs: networkx, matplotlib
"""

import ipaddress
import json
from collections import OrderedDict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx

ROOT = Path(__file__).resolve().parent.parent
FIG = ROOT / "figures"

# ---------------------------------------------------------------------------
# 1. The building (ASSUMED split; totals from the paper: 18 switches, 7 floors,
#    "more than 90" computers)
# ---------------------------------------------------------------------------
FLOORS = OrderedDict([
    # floor name: (floor switches, computers)
    ("Ground", (3, 14)),
    ("1st", (3, 14)),
    ("2nd", (3, 14)),
    ("3rd", (3, 14)),
    ("4th", (2, 12)),
    ("5th", (2, 12)),
    ("6th", (2, 12)),
])
TARGET = "Internet"


def floor_switches():
    """Yield (floor, switch name, computers on that switch)."""
    n = 0
    for floor, (sw, pcs) in FLOORS.items():
        base, extra = divmod(pcs, sw)
        for i in range(sw):
            n += 1
            yield floor, f"SW{n:02d}", base + (1 if i < extra else 0)


SWITCHES = list(floor_switches())
PCS = {f"PCs@{sw}": pcs for _, sw, pcs in SWITCHES}
TOTAL_PCS = sum(PCS.values())
assert len(SWITCHES) == 18 and TOTAL_PCS > 90


# ---------------------------------------------------------------------------
# 2. The three designs as graphs: nodes are devices, edges are cables
# ---------------------------------------------------------------------------
def documented(chain=False):
    g = nx.Graph()
    g.add_edges_from([
        ("Internet", "BTCL"),
        ("BTCL", "Media converter"),
        ("Media converter", "Router 2901"),
        ("Router 2901", "Proxy T320"),
        ("Proxy T320", "Core 2960"),
    ])
    for floor in FLOORS:
        on_floor = [sw for f, sw, _ in SWITCHES if f == floor]
        for i, sw in enumerate(on_floor):
            up = "Core 2960" if (i == 0 or not chain) else on_floor[i - 1]
            g.add_edge(up, sw)
    for _, sw, _ in SWITCHES:
        g.add_edge(sw, f"PCs@{sw}")
    return g


def improved():
    g = nx.Graph()
    g.add_edges_from([
        ("Internet", "BTCL"), ("Internet", "ISP-2"),
        ("BTCL", "Media converter"),
        ("Media converter", "Router 2901"),
        ("ISP-2", "Router-2"),
        ("Router 2901", "Router-2"),          # HSRP heartbeat / iBGP-free failover link
        ("Core-1", "Core-2"),                 # EtherChannel between the cores
        ("Proxy T320", "Core-1"), ("Proxy T320", "Core-2"),  # server VLAN, off the path
    ])
    for r in ("Router 2901", "Router-2"):
        for c in ("Core-1", "Core-2"):
            g.add_edge(r, c)
    for _, sw, _ in SWITCHES:
        g.add_edge(sw, "Core-1")
        g.add_edge(sw, "Core-2")
        g.add_edge(sw, f"PCs@{sw}")
    return g


ENDPOINTS = set(PCS) | {TARGET}


def connected_pcs(g):
    if TARGET not in g:
        return 0
    reach = nx.node_connected_component(g, TARGET)
    return sum(n for grp, n in PCS.items() if grp in reach)


def hops(g):
    """Devices a packet crosses from a computer to the ISP edge (shortest path)."""
    lengths = [nx.shortest_path_length(g, grp, TARGET) - 1 for grp in PCS]
    return min(lengths), max(lengths)


def summarise(name, g):
    devices = sorted(n for n in g.nodes if n not in ENDPOINTS)
    rows = []
    for dev in devices:
        h = g.copy()
        h.remove_node(dev)
        ok = connected_pcs(h)
        rows.append({"device": dev, "pcs_connected": ok, "pcs_cut_off": TOTAL_PCS - ok,
                     "percent": round(100 * ok / TOTAL_PCS, 1)})
    infra = g.subgraph([n for n in g.nodes if n not in PCS])
    cut_all = [r["device"] for r in rows if r["pcs_connected"] == 0]
    return {
        "design": name,
        "devices": len(devices),
        "links": g.number_of_edges() - len(PCS),
        "computers": TOTAL_PCS,
        "articulation_points": sorted(n for n in nx.articulation_points(infra) if n not in ENDPOINTS),
        "devices_that_cut_everyone": cut_all,
        "failures": rows,
        "mean_percent_after_single_failure": round(sum(r["percent"] for r in rows) / len(rows), 1),
        "worst_case": min(rows, key=lambda r: r["pcs_connected"]),
        "independent_paths_floor_switch_to_internet": nx.node_connectivity(g, "SW01", TARGET),
        "hops_pc_to_internet": hops(g),
    }


def as_tree(g, root="Internet"):
    """Print the network as an indented tree (breadth-first from the Internet)."""
    lines = []
    seen = {root}

    def walk(node, prefix, depth):
        kids = [n for n in sorted(g.neighbors(node), key=lambda n: (n.startswith("PCs"), n)) if n not in seen]
        for n in kids:
            seen.add(n)
        for i, n in enumerate(kids):
            last = i == len(kids) - 1
            label = f"{PCS[n]} computers" if n in PCS else n
            lines.append(f"{prefix}{'└── ' if last else '├── '}{label}")
            walk(n, prefix + ("    " if last else "│   "), depth + 1)

    lines.append(root)
    walk(root, "", 0)
    return lines


# ---------------------------------------------------------------------------
# 3. VLSM addressing plan for the improved design
# ---------------------------------------------------------------------------
VLANS = [
    # (vlan, name, hosts needed now, reason)
    (110, "WIFI-STAFF", 180, "laptops and phones of staff (ASSUMED ~2 per person)"),
    (120, "WIFI-GUEST", 100, "visitors, Internet only"),
    *[(10 * (i + 1), f"FLOOR-{f.upper()}", pcs + 6, f"{pcs} computers + printers/growth")
      for i, (f, (_, pcs)) in enumerate(FLOORS.items())],
    (99, "MGMT", 40, "18 floor switches, 2 cores, 2 routers, 14 access points, UPS cards"),
    (100, "SERVERS", 8, "proxy, DHCP/DNS, monitoring, file server"),
]


def vlsm(base="10.10.0.0/16"):
    free = [ipaddress.ip_network(base)]
    plan = []
    for vlan, name, need, why in sorted(VLANS, key=lambda v: -v[2]):
        prefix = 32 - (need + 2 - 1).bit_length()        # smallest block that fits need + net + broadcast
        size_ok = None
        for i, blk in enumerate(free):
            if blk.prefixlen <= prefix:
                size_ok = i
                break
        blk = free.pop(size_ok)
        sub = list(blk.subnets(new_prefix=prefix))
        net, rest = sub[0], sub[1:]
        # give back the rest, merged
        free[size_ok:size_ok] = list(ipaddress.collapse_addresses(rest))
        free.sort(key=lambda n: (n.network_address))
        hosts = net.num_addresses - 2
        plan.append({"vlan": vlan, "name": name, "need": need, "subnet": str(net),
                     "mask": str(net.netmask), "usable": hosts,
                     "gateway": str(net.network_address + 1),
                     "range": f"{net.network_address + 1} - {net.broadcast_address - 1}",
                     "broadcast": str(net.broadcast_address), "why": why})
    links = []
    blk = ipaddress.ip_network("10.10.255.0/24")
    for i, (a, b) in enumerate([("Router 2901", "Core-1"), ("Router 2901", "Core-2"),
                                ("Router-2", "Core-1"), ("Router-2", "Core-2")]):
        n = list(blk.subnets(new_prefix=30))[i]
        h = list(n.hosts())
        links.append({"link": f"{a} - {b}", "subnet": str(n), "a": str(h[0]), "b": str(h[1])})
    return sorted(plan, key=lambda p: p["vlan"]), links


def documented_addressing():
    wan = ipaddress.ip_network("123.49.39.96/29")
    lan = ipaddress.ip_network("192.168.10.0/24")
    return {
        "wan_subnet": str(wan), "wan_mask": str(wan.netmask), "wan_usable": wan.num_addresses - 2,
        "wan_hosts": f"{list(wan.hosts())[0]} - {list(wan.hosts())[-1]}",
        "wan_broadcast": str(wan.broadcast_address),
        "lan_subnet": str(lan), "lan_usable": lan.num_addresses - 2,
        "lan_used_by_pcs": TOTAL_PCS,
        "lan_utilisation_percent": round(100 * TOTAL_PCS / (lan.num_addresses - 2), 1),
    }


# ---------------------------------------------------------------------------
# 4. Charts
# ---------------------------------------------------------------------------
ORANGE, INDIGO, TEAL, SLATE = "#c2410c", "#3730a3", "#0f766e", "#64748b"


def style(ax):
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", alpha=0.25)


def chart_failure(res):
    order = [("ISP link (BTCL)", "BTCL", "BTCL"),
             ("Media converter", "Media converter", "Media converter"),
             ("Router", "Router 2901", "Router 2901"),
             ("Proxy server", "Proxy T320", "Proxy T320"),
             ("Core switch", "Core 2960", "Core-1"),
             ("Floor switch SW01", "SW01", "SW01"),
             ("Floor switch SW13", "SW13", "SW13")]
    series = [("documented", "As documented (2024 paper)", ORANGE),
              ("documented_chain", "As documented, switches chained (variant)", "#f59e0b"),
              ("improved", "Improved design", TEAL)]
    fig, ax = plt.subplots(figsize=(10, 4.6), dpi=160)
    w = 0.27
    for k, (key, label, col) in enumerate(series):
        cut = {r["device"]: r["pcs_cut_off"] for r in res[key]["failures"]}
        vals = [cut.get(d_imp if key == "improved" else d_doc, 0) for _, d_doc, d_imp in order]
        xs = [i + (k - 1) * w for i in range(len(order))]
        ax.bar(xs, vals, w, label=label, color=col)
        for x, v in zip(xs, vals):
            ax.text(x, v + 1.2, str(v), ha="center", va="bottom", fontsize=7, color="#334155")
    ax.set_xticks(range(len(order)), [o[0] for o in order], fontsize=8)
    ax.set_ylabel(f"Computers cut off (of {TOTAL_PCS})")
    ax.set_ylim(0, TOTAL_PCS * 1.15)
    ax.set_title("What one broken device takes down")
    style(ax)
    ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=3, fontsize=8)
    fig.tight_layout()
    save(fig, "fig-failure")


def chart_devices():
    labels = ["Computers", "Floor switches", "Core switch", "Router", "Proxy server", "Media converter"]
    vals = [TOTAL_PCS, 18, 1, 1, 1, 1]
    cols = ["#6366f1", "#0e7490", "#0f766e", "#c2410c", "#a21caf", "#64748b"]
    fig, ax = plt.subplots(figsize=(6.4, 4.2), dpi=160)
    wedges, _ = ax.pie(vals, colors=cols, startangle=90, counterclock=False,
                       wedgeprops=dict(width=0.38, edgecolor="white", linewidth=2))
    ax.text(0, 0.08, str(sum(vals)), ha="center", va="center", fontsize=22, fontweight="bold", color="#1e1b4b")
    ax.text(0, -0.16, "devices", ha="center", va="center", fontsize=10, color=SLATE)
    ax.legend(wedges, [f"{l}: {v}" for l, v in zip(labels, vals)], frameon=False,
              loc="center left", bbox_to_anchor=(1.0, 0.5), fontsize=9)
    ax.set_title("Device mix of the documented LAN")
    fig.tight_layout()
    save(fig, "fig-devices")


def chart_floors():
    names = list(FLOORS)
    sws = [v[0] for v in FLOORS.values()]
    pcs = [v[1] for v in FLOORS.values()]
    fig, ax = plt.subplots(figsize=(9, 4), dpi=160)
    xs = range(len(names))
    ax.bar([x - 0.2 for x in xs], pcs, 0.4, color="#6366f1", label="Computers")
    ax.bar([x + 0.2 for x in xs], sws, 0.4, color="#0e7490", label="Floor switches")
    for x, p, s in zip(xs, pcs, sws):
        ax.text(x - 0.2, p + 0.3, str(p), ha="center", fontsize=8)
        ax.text(x + 0.2, s + 0.3, str(s), ha="center", fontsize=8)
    ax.set_xticks(list(xs), [f"{n} floor" for n in names], fontsize=8.5)
    ax.set_title("Computers and switches per floor (split ASSUMED; totals from the paper)")
    style(ax)
    ax.legend(frameon=False)
    fig.tight_layout()
    save(fig, "fig-floors")


def chart_subnets(plan, doc):
    rows = [("Documented flat LAN\n192.168.10.0/24", doc["lan_used_by_pcs"], doc["lan_usable"])]
    rows += [(f"VLAN {p['vlan']} {p['name']}\n{p['subnet']}", p["need"], p["usable"]) for p in plan]
    fig, ax = plt.subplots(figsize=(9, 6), dpi=160)
    ys = range(len(rows))
    ax.barh(ys, [r[2] for r in rows], color="#e0e7ff", label="Usable addresses")
    ax.barh(ys, [r[1] for r in rows], color=[ORANGE] + [INDIGO] * (len(rows) - 1), label="Needed now")
    for y, (_, need, usable) in zip(ys, rows):
        ax.text(usable + 3, y, f"{need}/{usable}", va="center", fontsize=7.5, color="#334155")
    ax.set_yticks(list(ys), [r[0] for r in rows], fontsize=7.5)
    ax.invert_yaxis()
    ax.set_xlabel("Host addresses")
    ax.set_title("Address space: one flat /24 vs. a VLSM plan")
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="x", alpha=0.25)
    ax.legend(frameon=False, loc="lower right")
    fig.tight_layout()
    save(fig, "fig-subnets")


def save(fig, name):
    fig.savefig(FIG / f"{name}.png")
    fig.savefig(FIG / f"{name}.svg")
    plt.close(fig)


def main():
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    FIG.mkdir(exist_ok=True)
    graphs = {"documented": documented(), "documented_chain": documented(chain=True), "improved": improved()}
    res = {k: summarise(k, g) for k, g in graphs.items()}
    plan, links = vlsm()
    doc = documented_addressing()
    out = {
        "floors": {f: {"switches": s, "computers": p} for f, (s, p) in FLOORS.items()},
        "switches": [{"floor": f, "switch": sw, "computers": n} for f, sw, n in SWITCHES],
        "total_computers": TOTAL_PCS,
        "results": res,
        "addressing_documented": doc,
        "vlsm_plan": plan,
        "p2p_links": links,
        "tree_documented": as_tree(graphs["documented"]),
    }
    chart_failure(res)
    chart_devices()
    chart_floors()
    chart_subnets(plan, doc)
    (ROOT / "analysis" / "results.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")

    for r in res.values():
        print(f"\n== {r['design']} == devices {r['devices']}, links {r['links']}, computers {r['computers']}")
        print("  cut everyone:", r["devices_that_cut_everyone"])
        print("  articulation points:", r["articulation_points"])
        print("  mean % connected after one failure:", r["mean_percent_after_single_failure"])
        print("  worst:", r["worst_case"])
        print("  independent paths SW01->Internet:", r["independent_paths_floor_switch_to_internet"],
              " hops PC->Internet:", r["hops_pc_to_internet"])
    print("\n", json.dumps(doc, indent=1))
    for p in plan:
        print(f"  VLAN {p['vlan']:>3} {p['name']:<13} need {p['need']:>3}  {p['subnet']:<17} usable {p['usable']:>3}  gw {p['gateway']}")
    for l in links:
        print("  ", l)
    print("\n".join(out["tree_documented"][:14]), "\n ...")


if __name__ == "__main__":
    main()
