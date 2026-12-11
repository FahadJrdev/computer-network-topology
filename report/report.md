---
title: "The Network Topology of a Real Office Building"
subtitle: "How the 90+ computers of the BAEC Head Quarter in Dhaka are connected, analysed and redesigned"
author: "Ishan — Computer Network course project"
date: "December 2026"
abstract: |
  This project studies the computer network of a real organisation: the Head Quarter of the Bangladesh Atomic Energy Commission (BAEC) at Agargaon, Dhaka. Its local area network (LAN) was designed and deployed by BAEC's own network engineers and published in a peer-reviewed paper: O. Goni and M. A. Shameem, *Design, Deployment and Implementation of Local Area Network (LAN) at BAEC Head Quarter*, IJCSNS vol. 24 no. 4, 2024. The paper's topology diagram shows the whole chain from the Internet to the desks: the provider BTCL delivers fibre to a media converter, then a Cisco 2901 router, a Dell T320 proxy server with two network cards, a Cisco 2960 core switch, eighteen floor switches, and the workstations on seven floors, more than 90 computers in all, on one 192.168.10.0/24 subnet.

  The project redraws that network, separates what the paper states from what had to be assumed, and explains it with the vocabulary of a computer networks course: which topology it is (a tree, or extended star), how a packet travels from a desk to the Internet, how its IP addressing works and how much of it is used. A short Python program turns the network into a graph and fails every device in turn. In the network as documented, five devices (the provider link, the media converter, the router, the proxy server and the core switch) can each disconnect all 92 computers, and on average 73.9 % of computers stay online after a single failure. The project then proposes an improved hierarchical design with two providers, two edge routers, two Layer 3 core switches, one VLAN per floor with a VLSM addressing plan, Wi-Fi on every floor and the proxy moved off the forwarding path. In that design no single device disconnects everyone, and 96.2 % of computers stay online on average. The design is delivered in four affordable phases, with Cisco Packet Tracer configurations for a lab rebuild.
---

# Introduction

## Why a real network

The question this course asks is simple: in a real office, how many computers, switches and routers are there, and how are they connected to each other? An invented office can answer it with tidy numbers, but it teaches nothing about the decisions real engineers make. This project therefore starts from a network that exists, was built by the organisation's own engineers, and was published with its topology diagram.

## The source

All real data about the network comes from one published paper.

::: {custom-style="Source Box"}
**Primary data source.** O. Goni and M. A. Shameem, "Design, Deployment and Implementation of Local Area Network (LAN) at BAEC Head Quarter," *IJCSNS International Journal of Computer Science and Network Security*, vol. 24, no. 4, pp. 141–146, April 2024. DOI: <https://doi.org/10.22937/IJCSNS.2024.24.4.16>. Full text: <http://paper.ijcsns.org/07_book/202404/20240416.pdf>
:::

::: {custom-style="University Box"}
**Organisation.** Bangladesh Atomic Energy Commission (BAEC), Paramanu Bhaban, E-12/A, Agargaon, Sher-e-Bangla Nagar, Dhaka-1207: <https://baec.portal.gov.bd/>. Both authors work in the Computer System and Network Division of BAEC's Institute of Computer Science: Osman Goni (Engineer) and Md. Abu Shameem (Principal Engineer and divisional head).
:::

Two things make this source unusually good for a course project. First, the authors are the people who built the network, not outside observers. Second, the paper says the network was actually deployed and is running: "Currently, internet service is smoothly running at BAECHQ" (p. 143). Every fact about BAEC in this report carries the paper's page number. Where the paper is silent, for example on how the eighteen floor switches are spread over the seven floors, this report says **ASSUMED** and explains the choice.

## Scope and ethics

- This is a **desk study of a published paper**. No BAEC system was contacted, scanned or tested. Everything here is built from the paper and a model of it.
- The paper itself prints the organisation's public IP addresses in its Figure 1. They are repeated here only as published, to explain addressing. Nothing in this report is a claim about BAEC's network today.
- The diagrams are redrawn for this project; readers are referred to the paper for the original figure.

## Objectives

1. Reconstruct the BAEC Head Quarter LAN as documented: every device, how many of each, and how they connect.
2. Classify its topology and explain how data travels through it, from one desk to another and from a desk to the Internet.
3. Explain and check its IP addressing, and measure how much address space it uses.
4. Measure, with a graph model, what one broken device does to the 90+ computers.
5. Propose an improved design that fits a government budget, deliver it in phases, and show the gain with the same measurement.
6. Provide lab configurations so the design can be rebuilt in Cisco Packet Tracer.

# Background: network topology basics

## Physical and logical topology

Every network can be drawn twice. The **physical topology** is the cables: which socket goes to which switch, which switch to which router. The **logical topology** is how data actually flows and who can talk to whom: which devices share a subnet, which device is the gateway, where traffic is filtered. Two buildings can have identical cabling and completely different logical topologies, depending only on configuration. This report draws both.

## The six classic topologies

![Figure 1. The six classic network topologies. The BAEC Head Quarter LAN is a tree (hierarchical, or extended star), highlighted. The improved design in Chapter 6 is a hybrid: a redundant core with stars below it.](../figures/fig-topologies.png)

| Topology | How it is wired | What a single failure does | Where you meet it |
|---|---|---|---|
| Bus | Every device taps one shared cable | A cable break splits the network | Old coaxial Ethernet (10BASE2) |
| Ring | Each device connects to two neighbours | One break turns it into a bus; two breaks split it | Old Token Ring, metro fibre rings |
| Star | Every device has its own cable to one central switch | The centre failing stops everything; a cable failing stops one device | Every modern small office |
| Mesh | Every device connects to every other | Very little; many paths remain | Internet backbones, data-centre cores |
| Tree | Stars connected in layers below a root | A node failing cuts off everything below it | Multi-floor buildings, campuses |
| Hybrid | A mix, typically a meshed or redundant core with stars below | Depends on the core; usually no single point of failure | Well-designed enterprise networks |

A **full mesh** of *n* devices needs *n(n − 1)/2* links: 10 devices need 45 links, 92 computers would need 4,186. That is why real offices use stars and trees, and keep meshes for the few devices in the middle.

## The devices and what each one does

| Device | OSI layer | Job in this network |
|---|---|---|
| Media converter | 1 (Physical) | Turns the provider's fibre-optic signal into copper Ethernet the router can plug into |
| Router | 3 (Network) | Connects two different networks and chooses where packets go, using IP addresses |
| Switch | 2 (Data link) | Connects devices inside one network and delivers frames by MAC address, only to the right port |
| Layer 3 switch | 2 and 3 | A switch that can also route between VLANs at full speed; used as a core switch |
| Proxy server | 7 (Application) | Fetches web pages on behalf of users, keeps copies (cache) and decides who may browse |
| Access point | 1–2 | Connects wireless devices to the wired switch |
| Workstation | All | The end device: a user's computer with a network interface card (NIC) |

A useful way to remember the difference between a switch and a router: a **switch** moves frames *inside* one network using MAC addresses; a **router** moves packets *between* networks using IP addresses.

## The hierarchical design model

Cisco's campus design guidance divides a building network into three layers. The **access layer** is the switches that users plug into. The **distribution layer** aggregates access switches and applies policy. The **core layer** moves traffic fast between distribution blocks and to the Internet edge. In a single building the distribution and core layers are usually merged into one pair of switches, called a **collapsed core** (two-tier design). This is exactly the right size for a seven-floor headquarters, and it is the model the improved design in Chapter 6 uses.

## Cabling

The paper specifies **Cat-6 unshielded twisted pair with RJ-45 connectors** (p. 144). Cat-6 carries Gigabit Ethernet up to 100 metres per channel (90 m of fixed cable plus patch cords), and 10 Gb/s over shorter runs. Between floors, a vertical run plus horizontal runs can approach that limit, which is why risers between floors are often fibre. The provider's link into the building is fibre, which is why the paper's diagram shows a **media converter** in front of the router.

# The organisation and its network as documented

## The organisation

The Bangladesh Atomic Energy Commission was established in 1973 as a multidisciplinary research and development organisation for the peaceful use of nuclear energy, and the paper describes it as "the largest organization for scientific and technological research in Bangladesh" (pp. 141–142). Its Head Quarter is a multi-storey building, Paramanu Bhaban, at Agargaon in Dhaka.

According to the paper, the previous LAN "was not properly working; as a result, the internet service was interrupted." It was redesigned and upgraded with a Dell T320 proxy server, a Cisco 2901 router "and other network media", after which "internet service is smoothly running" (p. 143). The network studied here is that redesigned LAN.

## Documented network facts

| Item | What the paper states | Page |
|---|---|---|
| Size | "interconnects more than 90 computers using various network media" | 143 |
| Internet provider | BTCL; provider-side address 123.49.52.42 | Fig. 1, p. 143 |
| Provider hand-off | Media converter between the provider and the router | Fig. 1 |
| Router | Cisco 2901; Gi0/0 123.49.52.41 (to the provider), Gi0/1 123.49.39.97 (to the server) | 144, Fig. 1 |
| Proxy server | Dell T320; WAN 123.49.39.100, mask 255.255.255.248, gateway 123.49.39.97 | 143, Fig. 1 |
| Proxy LAN side | LAN port 192.168.10.1/24 (mask 255.255.255.0) | Fig. 1 |
| Proxy software | Squid on Linux: CentOS 6.5 in the text, Red Hat Enterprise Linux 6.2 in the figure | 144, Fig. 1 |
| Proxy purpose | Reduce Internet bandwidth charges and limit web access to authorised users/PCs | 144 |
| DNS | 203.112.194.243; server host name www.baec.org.bd | Fig. 1 |
| Core switch | Cisco 2960, managed, "for their backbone" | 144, Fig. 1 |
| Floor switches | "Floor LAN Switches, Switch 01 – Switch 18" | Fig. 1 |
| Floors | Ground, First, Second, Third, Fourth, Fifth and Sixth floors: "All Workstations" | Fig. 1 |
| Cabling | Cat-6 cable, RJ-45 8-position modular connectors | 144 |
| Wireless | None yet; access points and Wi-Fi listed as future work | 145 |
| Management | Router configured from a PC over the console port with a terminal emulator | 144 |

One inconsistency is worth noticing: the text says the proxy runs **CentOS 6.5** (p. 144), while Figure 1 labels it **Red Hat Enterprise Linux Server 6.2**. CentOS is a rebuild of Red Hat Enterprise Linux, so both are plausible, but they cannot both describe the same installation. Reading a source critically, and saying so, is part of the job.

## Reconstructed topology

![Figure 2. The BAEC Head Quarter LAN as documented (redrawn). Devices, addresses and counts come from Goni and Shameem (2024), Figure 1 and pp. 143–144. How the 18 floor switches and the computers are spread over the seven floors is not given in the paper and is drawn as a plausible split (ASSUMED). Red tags mark devices whose failure disconnects every computer.](../figures/fig-documented.png)

**Assumptions made to draw it** (ASSUMED):

- **Switches per floor.** The paper gives 18 floor switches and 7 floors but not the split. The lower four floors are given 3 switches each and the upper three floors 2 each (3 × 4 + 2 × 3 = 18).
- **Computers.** The paper says "more than 90". The model uses **92**: 14 on each of the lower four floors and 12 on each of the upper three, shared as evenly as possible between the switches on a floor (4 to 6 computers per switch).
- **Uplinks.** Figure 1 draws the floor switches as one block under the core switch. The model assumes each floor switch has its own cable to the core. Chapter 8 also tests the other common layout, where the switches on a floor are chained one after another.
- **Gateway.** The proxy's LAN port (192.168.10.1) is the only Layer 3 address shown on the LAN, so the model assumes it is the workstations' default gateway, and that the proxy also forwards (routes and translates) any non-web traffic.

## The network in numbers

| Device | Count | Model (from the paper) |
|---|---|---|
| Internet connection | 1 | BTCL, fibre |
| Media converter | 1 | not stated |
| Router | 1 | Cisco 2901 |
| Proxy server | 1 | Dell T320, Squid on Linux |
| Core switch | 1 | Cisco 2960 (managed) |
| Floor switches | 18 | not stated |
| Computers | 90+ (92 in the model) | not stated |
| Floors | 7 | Ground to Sixth |
| Subnets | 1 LAN (/24) + 1 WAN (/29) | — |

![Figure 3. The device mix of the documented LAN: 114 devices in the building, of which 92 are computers and 22 are network devices.](../figures/fig-devices.png)

![Figure 4. Computers and switches per floor. The totals (18 switches, 90+ computers, 7 floors) are from the paper; the split per floor is ASSUMED.](../figures/fig-floors.png)

The ratio is worth a comment. Eighteen switches for about 92 computers is roughly **five computers per switch**. Office switches usually have 8, 24 or 48 ports, so either many floor switches are small (8-port) switches serving individual rooms, or most ports are empty. The paper does not say which. It matters, because small desktop switches are usually unmanaged, and an unmanaged switch cannot be monitored, cannot carry VLANs and cannot stop a loop that someone creates with a stray patch cable.

# Topology analysis

## Which topology is it?

Physically, the BAEC LAN is a **tree**, also called a hierarchical or extended star. The core switch is the centre of a star whose arms are the eighteen floor switches, and each floor switch is the centre of a smaller star of computers. Above the core, the router, proxy, media converter and provider form a single chain to the root, the Internet.

![Figure 5. The documented network as a tree, from the Internet (depth 0) to the computers (depth 7). The switch-to-floor split and computer counts are ASSUMED.](../figures/fig-tree.png)

Logically, it is **one flat network**: a single subnet, 192.168.10.0/24, and a single broadcast domain shared by every computer on every floor. A broadcast sent by one computer on the sixth floor (an ARP request, for example) is delivered to every computer in the building.

## The topology as a program

A tree is a data structure as well as a network shape, so the network can be written as code. The project's analysis program (`analysis/topology.py`) builds the network as a graph, with devices as nodes and cables as edges, and then prints it as a tree by walking outwards from the Internet:

```text
Internet
└── BTCL
    └── Media converter
        └── Router 2901
            └── Proxy T320
                └── Core 2960
                    ├── SW01
                    │   └── 5 computers
                    ├── SW02
                    │   └── 5 computers
                    ├── SW03
                    │   └── 4 computers
                    ├── ...
                    └── SW18
                        └── 6 computers
```

The same graph is used in Chapter 8 to break devices one at a time and count who is cut off. The core of the walk is a recursive depth-first traversal:

```python
def walk(node, prefix):
    kids = [n for n in g.neighbors(node) if n not in seen]
    seen.update(kids)
    for i, n in enumerate(kids):
        last = i == len(kids) - 1
        print(prefix + ("└── " if last else "├── ") + label(n))
        walk(n, prefix + ("    " if last else "│   "))
```

## How a packet travels

Two journeys show how the devices work together.

**From one desk to another.** A computer on the third floor sends a file to a computer on the first floor. Both are in 192.168.10.0/24, so no router is involved. The sender uses ARP to learn the receiver's MAC address, then sends an Ethernet frame. Its floor switch forwards the frame up to the core switch, the core switch forwards it down to the first-floor switch, and that switch delivers it to the receiver's port. Three switches, no router: this is pure Layer 2 switching.

**From a desk to the Internet.** Figure 6 follows a web request.

![Figure 6. Flow chart of a web request in the documented network. Device addresses are from the paper's Figure 1; the workstation's address is an example.](../figures/fig-flow.png)

The request crosses six devices on the way out: floor switch, core switch, proxy server, router, media converter and the provider's equipment. That path is the only one. In graph terms, there is exactly **one path** from every floor switch to the Internet.

## Strengths of the documented design

- **Simple and understandable.** One subnet, one gateway, one path. A small IT team can run it and troubleshoot it with `ping` and `tracert`.
- **Star wiring at the edge.** A failed cable or computer affects only that computer.
- **A managed core switch.** The Cisco 2960 can be monitored and configured, and it supports VLANs and spanning tree, so the core is ready for growth.
- **Bandwidth control.** The Squid proxy caches pages and limits browsing to authorised users and PCs, the two goals the paper gives for it (p. 144), and it cuts Internet charges.
- **Modern cable.** Cat-6 supports Gigabit Ethernet to every desk.

## Weaknesses of the documented design

**N1. Five single points of failure.** The provider link, the media converter, the router, the proxy server and the core switch are each the only way through. If any one of them fails, all 90+ computers lose the Internet, and if the core switch fails, computers on different floors cannot even reach each other. The paper's own history shows this matters: the old LAN was replaced because Internet service kept being interrupted (p. 143).

**N2. The proxy server is in the forwarding path.** The Dell T320 is not just a cache; it sits between the router and the whole LAN, with the LAN's gateway address. A server is more likely to stop than a router or switch: disks fail, updates need reboots, and a cache can fill up. Every one of those events takes the building offline.

**N3. One flat network across seven floors.** All computers share one broadcast domain. That is workable at 92 hosts, but it means every broadcast reaches every floor, a fault on one floor (a loop, a misbehaving NIC) can affect all floors, and nothing separates, for example, administration from laboratories, or a future guest Wi-Fi from staff computers.

**N4. No wireless.** Staff laptops and phones have no network, which the paper itself lists as future work (p. 145).

**N5. Ageing software and hardware.** CentOS 6 reached end of life on 30 November 2020, so the proxy no longer receives security updates. Cisco announced the end of sale of the 2900-series routers in 2016 and stopped security fixes for them in December 2020 (Cisco EOL11158). The Cisco 2901 has two built-in Gigabit ports, and both are already used (Gi0/0 to the provider, Gi0/1 to the proxy), so a second provider would need an extra interface module.

**N6. Unknown floor switches and undocumented wiring.** The models of the 18 floor switches are not given. If some are unmanaged, they cannot be monitored and cannot carry VLANs, and a loop through one of them can stop the whole flat network.

**N7. No monitoring described.** The paper's conclusion says monitoring is "mandatory" for a public-service network (p. 145), but no monitoring system appears in the design.

# IP addressing and subnetting

## The two documented subnets

The paper's Figure 1 shows two IPv4 subnets.

**The WAN segment between router and proxy: 123.49.39.96/29.** The proxy's WAN address is 123.49.39.100 with mask 255.255.255.248. A mask of 255.255.255.248 has 29 one-bits, so the prefix is /29 and the block holds 2^(32−29) = **8 addresses**. Blocks of 8 start at multiples of 8, so .100 lies in the block **.96 to .103**:

| Address | Role |
|---|---|
| 123.49.39.96 | Network address |
| 123.49.39.97 | Router Gi0/1, the proxy's gateway |
| 123.49.39.98 – .99 | Free (public, usable) |
| 123.49.39.100 | Proxy server WAN port |
| 123.49.39.101 – .102 | Free (public, usable) |
| 123.49.39.103 | Broadcast address |

So the /29 gives **6 usable** public addresses, of which 2 are used. The 4 free ones could host public services such as a web or mail server.

**The LAN: 192.168.10.0/24.** The proxy's LAN port is 192.168.10.1 with mask 255.255.255.0, so the LAN is 192.168.10.0/24: 256 addresses, of which **254 are usable** (192.168.10.1 to 192.168.10.254). This is a private range (RFC 1918), not routable on the Internet, so traffic from the LAN must be translated (NAT) or proxied before it leaves the building. With 92 computers the LAN uses **36.2 %** of its addresses.

**The provider link.** The router's Gi0/0 is 123.49.52.41 and the provider side is 123.49.52.42. The mask is not shown; a point-to-point link like this is normally a /30 (4 addresses, 2 usable), which fits these two addresses exactly (ASSUMED).

## Is one /24 enough?

For address count, yes: 254 addresses for about 92 computers leaves room to grow to nearly three times the size. The problem with one /24 is not its size but its **flatness** (weakness N3): one broadcast domain for the whole building, and no way to treat floors or groups of users differently. Adding staff Wi-Fi (perhaps 180 laptops and phones) and guest Wi-Fi to this one subnet would exhaust it and mix visitors with staff.

## A VLSM plan for the improved design

Variable-length subnet masking (VLSM) gives each network a block sized to its needs instead of one size for all. The plan below takes the private block 10.10.0.0/16 and allocates the largest need first, which is what keeps VLSM blocks from overlapping. For each network the host requirement is rounded up to the next power of two, after adding 2 for the network and broadcast addresses: a need of 20 hosts needs 22 addresses, so a /27 (32 addresses, 30 usable).

| VLAN | Name | Hosts needed | Subnet | Mask | Usable | Gateway |
|---|---|---|---|---|---|---|
| 10 | FLOOR-GROUND | 20 | 10.10.1.192/27 | 255.255.255.224 | 30 | 10.10.1.193 |
| 20 | FLOOR-1ST | 20 | 10.10.1.224/27 | 255.255.255.224 | 30 | 10.10.1.225 |
| 30 | FLOOR-2ND | 20 | 10.10.2.0/27 | 255.255.255.224 | 30 | 10.10.2.1 |
| 40 | FLOOR-3RD | 20 | 10.10.2.32/27 | 255.255.255.224 | 30 | 10.10.2.33 |
| 50 | FLOOR-4TH | 18 | 10.10.2.64/27 | 255.255.255.224 | 30 | 10.10.2.65 |
| 60 | FLOOR-5TH | 18 | 10.10.2.96/27 | 255.255.255.224 | 30 | 10.10.2.97 |
| 70 | FLOOR-6TH | 18 | 10.10.2.128/27 | 255.255.255.224 | 30 | 10.10.2.129 |
| 99 | MGMT | 40 | 10.10.1.128/26 | 255.255.255.192 | 62 | 10.10.1.129 |
| 100 | SERVERS | 8 | 10.10.2.160/28 | 255.255.255.240 | 14 | 10.10.2.161 |
| 110 | WIFI-STAFF | 180 | 10.10.0.0/24 | 255.255.255.0 | 254 | 10.10.0.1 |
| 120 | WIFI-GUEST | 100 | 10.10.1.0/25 | 255.255.255.128 | 126 | 10.10.1.1 |

Floor needs are the floor's computers plus 6 for printers and growth. Management covers the 18 floor switches, 2 core switches, 2 routers, 14 access points and UPS cards. Staff Wi-Fi assumes about two devices per person (ASSUMED). The four point-to-point links between the routers and the core switches use /30 blocks from 10.10.255.0/28: 10.10.255.0/30, .4/30, .8/30 and .12/30.

The whole plan uses addresses 10.10.0.0 to 10.10.2.175 plus one /28 for the links, about 1 % of the /16, so every network can grow without renumbering.

![Figure 7. Address space: the documented flat /24 (orange) against each subnet of the VLSM plan (indigo). The light bar is the usable size; the dark bar is what is needed now.](../figures/fig-subnets.png)

# Improved design

## Design goals

1. **No single device should disconnect the whole building.** (Fixes N1 and N2.)
2. **One VLAN per floor**, plus separate VLANs for management, servers, staff Wi-Fi and guests. (Fixes N3.)
3. **Wi-Fi on every floor**, as the paper itself planned. (Fixes N4.)
4. **Keep what works**: the Cat-6 cabling, the Cisco 2901 (until it is replaced), the Dell T320 and the Squid cache.
5. **Affordable in phases**, so that each step improves the network on its own.

## Proposed topology

![Figure 8. The improved design: two providers, two edge routers, two Layer 3 core switches joined by an EtherChannel, every floor switch with one uplink to each core, Wi-Fi access points on every floor, and the proxy server moved into a server VLAN off the forwarding path.](../figures/fig-improved.png)

The design is a **two-tier collapsed core**, a hybrid topology: a small redundant core at the top and stars below it.

- **Internet edge.** BTCL stays as the first provider. A second provider enters the building by a different route, so one dug-up cable cannot cut both. Each provider ends on its own router: the existing Cisco 2901 and a second router. Each router performs NAT for its provider.
- **Core.** Two Layer 3 switches replace the single Cisco 2960 as the core. They are the default gateways for every VLAN, using HSRP: Core 1 is active and Core 2 takes over the gateway address within seconds if Core 1 fails. Two links bundled as an EtherChannel join them. Core 1 is the spanning-tree root, Core 2 the backup root.
- **Routing to the Internet.** Each core has a default route to Router 1 and a backup ("floating") default route to Router 2 with a higher administrative distance. If Router 1 or its link fails, traffic moves to Router 2. On real equipment, IP SLA tracking also detects a failure beyond the router, inside the provider.
- **Access layer.** Every floor switch has two uplinks, one to each core switch. Spanning tree blocks one uplink in normal operation and opens it if the other fails. Unmanaged floor switches are replaced with managed, PoE-capable switches over time (phase 3), so that every switch can carry VLANs and power the access points.
- **Wi-Fi.** Two access points per floor, 14 in total, powered from the floor switches (PoE). They broadcast two networks: staff Wi-Fi (VLAN 110) and guest Wi-Fi (VLAN 120), which reaches the Internet only.
- **Servers off the path.** The Dell T320 moves into the server VLAN with the DHCP/DNS service and a monitoring server. Browsers find the proxy through a proxy auto-configuration (PAC) file that says "use the proxy, and if it does not answer, go direct". The proxy keeps its cache and its user control, but if it stops, browsing continues.
- **Power and monitoring.** A UPS in every wiring closet and for the core and servers, and SNMP monitoring of every switch, router and UPS, as the paper's conclusion asks for.

## Why not a full three-layer design?

A separate distribution layer makes sense when there are several buildings or many wiring closets per floor. In one seven-floor building, the two core switches can do the distribution job too. A third layer would add devices, cost and failure points without adding a path the collapsed core does not already have.

## An alternative for the access layer

The design keeps 18 floor switches so the comparison with the documented network is fair. A cleaner alternative is **one 48-port PoE switch per floor**: 7 access switches instead of 18, fewer devices to manage, and every port on a floor in one place. The trade-off is the size of a failure. One switch failing would disconnect a whole floor (12 to 14 computers) instead of 4 to 6. With dual uplinks and a cold spare switch on the shelf, many network teams accept that trade.

## VLANs and addressing

Each floor gets its own VLAN and /27 subnet (Chapter 5). The core switches route between VLANs, so a computer on the third floor still reaches the file server or a colleague on the first floor, but broadcasts stay on their own floor. DHCP runs on a server in the server VLAN; the core switches relay requests to it with `ip helper-address`. Management traffic (SSH to switches, SNMP) uses VLAN 99 only.

## Comparison

| Property | As documented | Improved design |
|---|---|---|
| Topology | Tree (extended star) | Hybrid: redundant collapsed core + stars |
| Internet providers | 1 (BTCL) | 2 (BTCL + a second provider) |
| Routers | 1 (Cisco 2901) | 2 |
| Core switches | 1 (Cisco 2960, Layer 2) | 2 Layer 3 switches with HSRP |
| Floor switch uplinks | 1 each | 2 each (one per core) |
| Proxy server | In the forwarding path, LAN gateway | In the server VLAN, off the path |
| Subnets | 1 LAN /24 | 11 VLANs with VLSM + 4 × /30 links |
| Broadcast domains | 1 | 11 |
| Wi-Fi | None | 14 access points, staff and guest networks |
| Devices that disconnect everyone | 5 | 0 |

# Implementation plan

A government organisation buys equipment through annual budgets and tenders, so the design is split into phases. Each phase leaves the network working and better than before, and the first costs almost nothing.

| Phase | Work | Fixes | Cost |
|---|---|---|---|
| 0. Document and secure what exists | Label every cable and switch; record each floor switch's model and port count; back up the router and switch configurations; set up SNMP monitoring on a spare PC; keep a configured spare floor switch | N6, N7 | Very low |
| 1. Take the proxy off the path | Add one Layer 3 core switch (Core 1) as the LAN gateway with the floor VLANs; move the Dell T320 to the server VLAN; publish the PAC file; route from Core 1 to the 2901. Upgrade the proxy's operating system to a supported release | N2, N3, part of N5 | Medium |
| 2. Remove the remaining single points | Add the second provider and the second router; add Core 2 with HSRP and the EtherChannel; give every floor switch its second uplink; add UPS units | N1 | High |
| 3. Wireless and access refresh | Replace unmanaged floor switches with managed PoE switches; install 14 access points with the staff and guest VLANs; replace the end-of-support 2901 | N4, N5, N6 | High |

**Order matters.** Phase 1 comes before phase 2 because taking the proxy off the path removes the most likely failure (a server) at the lowest cost. Phase 2 is the one that removes every single point of failure, so it is the one to defend in a budget request.

**Cut-over without downtime.** Each phase can be done outside office hours: the new core is installed beside the old one, floors are moved one at a time to their new VLAN, and the old path stays available until every floor has been tested.

# Evaluation

## Method: single-device failure analysis

To compare the documented network and the improved design fairly, both are modelled as graphs in Python with the NetworkX library. Devices are nodes and cables are edges; each floor switch has its group of computers attached (Chapter 3). The program removes one device at a time, then counts how many of the 92 computers can still reach the Internet. It also reports the **articulation points**, the graph-theory name for nodes whose removal splits a graph, and the number of independent paths from a floor switch to the Internet.

Three versions are tested:

- **As documented**: every floor switch has its own uplink to the core (the main assumption).
- **As documented, chained**: the switches on each floor are connected one after another, and only the first is cabled to the core. This tests how much the uplink assumption matters.
- **Improved design**: as in Chapter 6, with the proxy off the path.

## Results

| Measure | As documented | Documented, chained | Improved design |
|---|---|---|---|
| Network devices modelled (incl. the provider) | 23 | 23 | 26 |
| Links between network devices | 23 | 23 | 49 |
| Devices whose failure disconnects all 92 computers | 5 | 5 | **0** |
| Largest loss from one failure | 92 computers | 92 computers | 6 computers |
| Average share still online after one failure | 73.9 % | 70.6 % | **96.2 %** |
| Independent paths from a floor switch to the Internet | 1 | 1 | **2** |
| Devices a packet crosses to reach a provider | 6 | 6 to 8 | 4 to 5 |

![Figure 9. Computers cut off when one device fails. In the documented network (orange) each of the five devices on the central chain disconnects all 92 computers; in the improved design (teal) the worst single failure is one floor switch.](../figures/fig-failure.png)

## Interpretation

- **The five devices on the chain dominate everything.** In the documented network, the provider link, media converter, router, proxy and core switch are all articulation points. Losing any one is a building-wide outage, whatever the floor wiring.
- **Floor wiring changes the small numbers, not the big ones.** Chaining switches on a floor makes the first switch on each floor cut off the whole floor (12 to 14 computers instead of 4 to 6), and lowers the average from 73.9 % to 70.6 %. It does not change the five building-wide failures. The main conclusion does not depend on the uplink assumption.
- **The improved design has no articulation points.** Every floor switch has two independent paths to the Internet. The only failures left are single floor switches, each affecting the 4 to 6 computers plugged into it, which a spare switch fixes in minutes.
- **Shorter path.** Taking the proxy out of the forwarding path means a packet crosses four or five devices instead of six on the way to a provider.

## Limitations

- The per-floor split of switches and computers is assumed. The totals are from the paper.
- Devices are modelled as simply working or not working. Partial failures, overload and link speed are not modelled, so the analysis does not show that the second provider may be slower.
- The improved design assumes browsers fall back to direct access when the proxy is down (the PAC file). Without that fallback, the proxy would still stop web browsing, though not other traffic.
- A failure of the building's power is outside the graph. The UPS units in phase 2 address it.

## Verification test plan (Packet Tracer lab)

| # | Test | Expected result |
|---|---|---|
| 1 | `ipconfig` on a PC in each floor VLAN | Address from that floor's /27, gateway .1 of the block |
| 2 | Ping between PCs on two different floors | Succeeds; `tracert` shows one hop through the core gateway |
| 3 | Ping 8.8.8.8 (simulated Internet server) from a PC | Succeeds through Router 1 |
| 4 | Shut down Router 1 | Ping resumes through Router 2 within seconds (floating route) |
| 5 | Shut down Core 1 | Core 2 becomes HSRP active; pings resume |
| 6 | Unplug one uplink of a floor switch | Spanning tree unblocks the other uplink; pings resume |
| 7 | Power off the proxy server | Internet still works for the PCs |
| 8 | PC in WIFI-GUEST pings a floor-VLAN PC | Fails (blocked by access list); Internet works |
| 9 | `show standby brief` and `show spanning-tree` on the cores | Core 1 active and root, Core 2 standby |
| 10 | `show etherchannel summary` | Port-channel up with two member links |

# Conclusion

The BAEC Head Quarter LAN is a clean example of the most common building network: a **tree**, with more than 90 computers on seven floors connected through 18 floor switches to one core switch, and from there through one proxy server, one router and one media converter to one Internet provider. It is simple, it is well cabled, and according to its own engineers it fixed the Internet outages of the network before it.

Seen as a topology, its weakness is the chain at the top. Five devices are each the only way through, so on average one random device failure leaves only 73.9 % of computers online, and five particular failures leave none. The proxy server, the most failure-prone of them, sits directly in that chain.

The improved design keeps the cabling and the existing equipment and changes the shape at the top: two providers, two routers and two core switches, each floor switch connected to both cores, and the proxy moved beside the path instead of in it. One VLAN per floor with a VLSM plan splits the single broadcast domain into eleven, and adds the Wi-Fi the paper planned. With those changes, no single device disconnects the building, and 96.2 % of computers stay online on average after any single failure.

Four lessons are worth saying out loud in a presentation:

1. **Topology decides what a failure does.** In a tree, every device above you is a single point of failure for you.
2. **Physical and logical topology are different pictures.** The cabling here is a tree; the addressing is one flat network; the improvement changes both.
3. **Read sources critically.** The paper gives two different operating systems for the same server, and it does not give the floor-by-floor numbers, so they had to be assumed and labelled.
4. **Design within the budget.** The phased plan lets each step stand on its own, starting with work that costs almost nothing.

## Future work

- Visit the building (with permission) to record the real per-floor switch models and port counts, and rerun the analysis with them.
- Add link speeds to the graph model to simulate traffic during a failover.
- Plan Wi-Fi coverage per floor from the floor plans with a site survey.
- Move to IPv6 alongside IPv4 (dual stack), since Bangladeshi providers increasingly offer it.

# References {-}

1. O. Goni and M. A. Shameem, "Design, Deployment and Implementation of Local Area Network (LAN) at BAEC Head Quarter," *IJCSNS International Journal of Computer Science and Network Security*, vol. 24, no. 4, pp. 141–146, Apr. 2024. doi:10.22937/IJCSNS.2024.24.4.16. <http://paper.ijcsns.org/07_book/202404/20240416.pdf>
2. Bangladesh Atomic Energy Commission, official portal. <https://baec.portal.gov.bd/>
3. A. S. Tanenbaum, N. Feamster and D. Wetherall, *Computer Networks*, 6th ed. Pearson, 2021.
4. B. A. Forouzan, *Data Communications and Networking*, 5th ed. McGraw-Hill, 2013.
5. Cisco Systems, "Campus LAN and Wireless LAN Solution Design Guide," Cisco Validated Design. <https://www.cisco.com/c/en/us/td/docs/solutions/CVD/Campus/cisco-campus-lan-wlan-design-guide.html>
6. Y. Rekhter et al., "Address Allocation for Private Internets," RFC 1918, IETF, 1996. <https://www.rfc-editor.org/rfc/rfc1918>
7. V. Fuller and T. Li, "Classless Inter-domain Routing (CIDR)," RFC 4632, IETF, 2006. <https://www.rfc-editor.org/rfc/rfc4632>
8. Cisco Systems, "End-of-Sale and End-of-Life Announcement for the Cisco 2900 Series Integrated Services Routers," EOL11158. <https://www.cisco.com/c/en/us/products/collateral/routers/2900-series-integrated-services-routers-isr/eos-eol-notice-c51-737831.html>
9. The CentOS Project, "CentOS Community Newsletter, December 2020" (CentOS 6 end of life, 30 November 2020). <https://blog.centos.org/2020/12/centos-community-newsletter-december-2020-2012/>
10. A. Hagberg, D. Schult and P. Swart, "Exploring network structure, dynamics, and function using NetworkX," *Proc. 7th Python in Science Conference (SciPy)*, 2008.
11. IEEE 802.1Q, "Bridges and Bridged Networks" (VLANs and spanning tree), IEEE Standards Association.
12. Squid Cache project, "Squid: Optimising Web Delivery." <http://www.squid-cache.org/>

# Appendix A: Lab configuration (Cisco Packet Tracer) {-}

The improved design can be rebuilt in Cisco Packet Tracer with a 2901 router for each edge router, a 3650-24PS Layer 3 switch for each core, 2960 switches for the floors (one per floor is enough for the lab), a server for DHCP, a server as the proxy, and a server named "Internet" at 8.8.8.8 behind two "ISP" routers. Interface names below match Packet Tracer's default modules; adjust them to the devices you place.

## A.1 Router 1 (Cisco 2901, BTCL) {-}

```text
hostname R1
!
interface GigabitEthernet0/0
 description To ISP1 (BTCL) via media converter
 ip address 123.49.52.41 255.255.255.252
 ip nat outside
 no shutdown
!
interface GigabitEthernet0/1
 description To Core-1
 ip address 10.10.255.1 255.255.255.252
 ip nat inside
 no shutdown
!
interface GigabitEthernet0/0/0
 description To Core-2 (HWIC/EHWIC port)
 ip address 10.10.255.5 255.255.255.252
 ip nat inside
 no shutdown
!
access-list 10 permit 10.10.0.0 0.0.255.255
ip nat inside source list 10 interface GigabitEthernet0/0 overload
!
ip route 0.0.0.0 0.0.0.0 123.49.52.42
ip route 10.10.0.0 255.255.0.0 10.10.255.2
ip route 10.10.0.0 255.255.0.0 10.10.255.6 5
```

## A.2 Router 2 (second provider) {-}

```text
hostname R2
!
interface GigabitEthernet0/0
 description To ISP2
 ip address 203.0.113.2 255.255.255.252
 ip nat outside
 no shutdown
!
interface GigabitEthernet0/1
 description To Core-1
 ip address 10.10.255.9 255.255.255.252
 ip nat inside
 no shutdown
!
interface GigabitEthernet0/0/0
 description To Core-2
 ip address 10.10.255.13 255.255.255.252
 ip nat inside
 no shutdown
!
access-list 10 permit 10.10.0.0 0.0.255.255
ip nat inside source list 10 interface GigabitEthernet0/0 overload
!
ip route 0.0.0.0 0.0.0.0 203.0.113.1
ip route 10.10.0.0 255.255.0.0 10.10.255.14
ip route 10.10.0.0 255.255.0.0 10.10.255.10 5
```

203.0.113.0/24 is a documentation range (RFC 5737), used here because the second provider is hypothetical.

## A.3 Core 1 (Layer 3 switch, HSRP active, spanning-tree root) {-}

```text
hostname CORE-1
ip routing
!
vlan 10
 name FLOOR-GROUND
vlan 20
 name FLOOR-1ST
vlan 30
 name FLOOR-2ND
vlan 40
 name FLOOR-3RD
vlan 50
 name FLOOR-4TH
vlan 60
 name FLOOR-5TH
vlan 70
 name FLOOR-6TH
vlan 99
 name MGMT
vlan 100
 name SERVERS
vlan 110
 name WIFI-STAFF
vlan 120
 name WIFI-GUEST
!
spanning-tree mode rapid-pvst
spanning-tree vlan 10,20,30,40,50,60,70,99,100,110,120 root primary
!
! --- EtherChannel to Core-2 ---
interface range GigabitEthernet1/0/23 - 24
 channel-group 1 mode active
!
interface Port-channel1
 switchport mode trunk
 switchport trunk allowed vlan 10,20,30,40,50,60,70,99,100,110,120
!
! --- trunks down to the floor switches (one per floor in the lab) ---
interface range GigabitEthernet1/0/1 - 7
 switchport mode trunk
 switchport trunk allowed vlan 10,20,30,40,50,60,70,99,110,120
!
! --- routed links to the edge routers ---
interface GigabitEthernet1/0/20
 description To R1
 no switchport
 ip address 10.10.255.2 255.255.255.252
!
interface GigabitEthernet1/0/21
 description To R2
 no switchport
 ip address 10.10.255.10 255.255.255.252
!
! --- one gateway (SVI) per VLAN, shared with Core-2 by HSRP ---
interface Vlan10
 ip address 10.10.1.194 255.255.255.224
 standby 10 ip 10.10.1.193
 standby 10 priority 110
 standby 10 preempt
 ip helper-address 10.10.2.162
!
interface Vlan20
 ip address 10.10.1.226 255.255.255.224
 standby 20 ip 10.10.1.225
 standby 20 priority 110
 standby 20 preempt
 ip helper-address 10.10.2.162
!
! ... Vlan30 to Vlan70 follow the same pattern with the addresses in Chapter 5 ...
!
interface Vlan99
 ip address 10.10.1.130 255.255.255.192
 standby 99 ip 10.10.1.129
 standby 99 priority 110
 standby 99 preempt
!
interface Vlan100
 ip address 10.10.2.163 255.255.255.240
 standby 100 ip 10.10.2.161
 standby 100 priority 110
 standby 100 preempt
!
interface Vlan110
 ip address 10.10.0.2 255.255.255.0
 standby 110 ip 10.10.0.1
 standby 110 priority 110
 standby 110 preempt
 ip helper-address 10.10.2.162
!
interface Vlan120
 ip address 10.10.1.2 255.255.255.128
 standby 120 ip 10.10.1.1
 standby 120 priority 110
 standby 120 preempt
 ip helper-address 10.10.2.162
 ip access-group GUEST-IN in
!
! guests may reach DHCP/DNS and the Internet, nothing internal
ip access-list extended GUEST-IN
 permit udp any any eq bootps
 permit udp any host 10.10.2.162 eq domain
 deny   ip any 10.10.0.0 0.0.255.255
 permit ip any any
!
! default route to R1, floating backup to R2
ip route 0.0.0.0 0.0.0.0 10.10.255.1
ip route 0.0.0.0 0.0.0.0 10.10.255.9 10
```

## A.4 Core 2 (HSRP standby, backup root) {-}

Core 2 is configured the same way with these differences: `hostname CORE-2`; `spanning-tree vlan ... root secondary`; each SVI uses the next address (for example `ip address 10.10.1.195 255.255.255.224` on Vlan10) and `standby <n> priority 100`; its routed links are 10.10.255.6/30 to R1 and 10.10.255.14/30 to R2; and its routes are:

```text
ip route 0.0.0.0 0.0.0.0 10.10.255.5
ip route 0.0.0.0 0.0.0.0 10.10.255.13 10
```

## A.5 Floor switch (Cisco 2960, third floor shown) {-}

```text
hostname SW-3F
!
vlan 40
 name FLOOR-3RD
vlan 99
 name MGMT
vlan 110
 name WIFI-STAFF
vlan 120
 name WIFI-GUEST
!
spanning-tree mode rapid-pvst
!
! --- uplinks: one to each core ---
interface GigabitEthernet0/1
 description Uplink to CORE-1
 switchport mode trunk
 switchport trunk allowed vlan 40,99,110,120
!
interface GigabitEthernet0/2
 description Uplink to CORE-2
 switchport mode trunk
 switchport trunk allowed vlan 40,99,110,120
!
! --- desks ---
interface range FastEthernet0/1 - 20
 switchport mode access
 switchport access vlan 40
 spanning-tree portfast
 spanning-tree bpduguard enable
!
! --- access points (trunk: staff + guest SSIDs, AP managed in VLAN 99) ---
interface range FastEthernet0/21 - 22
 switchport mode trunk
 switchport trunk native vlan 99
 switchport trunk allowed vlan 99,110,120
!
interface Vlan99
 ip address 10.10.1.140 255.255.255.192
!
ip default-gateway 10.10.1.129
```

## A.6 DHCP server (server VLAN, 10.10.2.162) {-}

In Packet Tracer, open the server's **Services → DHCP** tab and add one pool per VLAN. Each pool's default gateway is the HSRP address of its VLAN and its DNS server is 10.10.2.162:

| Pool | Default gateway | Start address | Subnet mask | Maximum users |
|---|---|---|---|---|
| FLOOR-GROUND | 10.10.1.193 | 10.10.1.200 | 255.255.255.224 | 22 |
| FLOOR-3RD | 10.10.2.33 | 10.10.2.40 | 255.255.255.224 | 22 |
| WIFI-STAFF | 10.10.0.1 | 10.10.0.20 | 255.255.255.0 | 230 |
| WIFI-GUEST | 10.10.1.1 | 10.10.1.20 | 255.255.255.128 | 100 |

The remaining floor pools follow the same pattern. Starting each pool a few addresses above the gateway leaves room for the core switches' own SVI addresses and printers with fixed addresses.

# Appendix B: Server and host configuration {-}

## B.1 The documented proxy server (as described in the paper) {-}

The paper configures the Dell T320 on CentOS 6, where each network card is set in a file under `/etc/sysconfig/network-scripts/` and the service is restarted with `service network restart` (p. 145). Using the addresses from the paper's Figure 1, the two cards would be:

```text
# /etc/sysconfig/network-scripts/ifcfg-eth0   (WAN side, to router Gi0/1)
DEVICE=eth0
BOOTPROTO=static
IPADDR=123.49.39.100
NETMASK=255.255.255.248
GATEWAY=123.49.39.97
ONBOOT=yes

# /etc/sysconfig/network-scripts/ifcfg-eth1   (LAN side, to the core 2960)
DEVICE=eth1
BOOTPROTO=static
IPADDR=192.168.10.1
NETMASK=255.255.255.0
ONBOOT=yes
```

The paper's two goals for the proxy, caching to save bandwidth and limiting browsing to authorised users, correspond to a few lines of `/etc/squid/squid.conf`. This is an illustrative minimum, not the paper's own file:

```text
http_port 3128
acl baec_lan src 192.168.10.0/24
http_access allow baec_lan
http_access deny all
cache_dir ufs /var/spool/squid 20000 16 256
dns_nameservers 203.112.194.243
```

For traffic that is not web browsing to leave the LAN, the proxy must also forward packets and translate addresses (ASSUMED; the paper does not say how this is done):

```text
sysctl -w net.ipv4.ip_forward=1
iptables -t nat -A POSTROUTING -s 192.168.10.0/24 -o eth0 -j MASQUERADE
```

## B.2 The proxy in the improved design {-}

In the improved design the server has a single card in the server VLAN (for example 10.10.2.170/28, gateway 10.10.2.161), routes nothing, and only serves web requests. Browsers find it through a PAC file published on the server:

```javascript
function FindProxyForURL(url, host) {
  if (isInNet(dnsResolve(host), "10.10.0.0", "255.255.0.0")) return "DIRECT";
  return "PROXY 10.10.2.170:3128; DIRECT";
}
```

The final `DIRECT` is what takes the proxy off the critical path: if it does not answer, the browser goes straight to the Internet through the routers.

## B.3 Checking a workstation (Windows) {-}

```text
ipconfig /all          shows the address, mask, gateway and DNS server
ping 10.10.1.193       reaches the floor gateway (HSRP address)
tracert 8.8.8.8        lists every router hop to the Internet
arp -a                 shows the MAC addresses this PC has learned
nslookup example.com   checks that DNS answers
```

On the documented network, `tracert` from a workstation would show 192.168.10.1 (the proxy) as the first hop and 123.49.39.97 (the router) as the second.
