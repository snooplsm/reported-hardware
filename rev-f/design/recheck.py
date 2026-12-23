"""Read only the saved Rev F PCB. Requires sexpdata and shapely 2.x."""
from collections import Counter
from hashlib import sha256
from itertools import combinations
from math import dist
from pathlib import Path

from sexpdata import loads
from shapely import LineString, Point, Polygon, STRtree, box, union_all

root = Path(__file__).resolve().parents[1]
raw = (root / "R20-F-ring.kicad_pcb").read_bytes()
board = loads(raw.decode())
issues, lines = [], ["R20-F serialized ring geometry | mm", "Board SHA256 " + sha256(raw).hexdigest()]


def check(ok, reason):
    if not ok:
        issues.append(reason)


def many(item, name):
    return [s for s in item if isinstance(s, list) and str(s[0]) == name]


def row(item, name):
    entry, = many(item, name)
    return entry[1:]


def one(item, name):
    return row(item, name)[0]


def poly(item, x, y):
    assert one(item, "width") == 0 and str(one(item, "fill")) in ("yes", "solid")
    p = Polygon([(u+x, v+y) for _, u, v in many(row(item, "pts"), "xy")])
    assert p.is_valid and p.area > 0
    return p


def disk(c, r):
    return Point(c).buffer(r, quad_segs=96)


def gap(objects):
    return min(a.distance(b) for a, b in combinations(objects, 2))


assert {str(q[0]) for q in board[1:]} <= set(
    "version generator general paper layers setup net footprint gr_circle segment via gr_text".split())
assert one(row(board, "setup"), "pad_to_mask_clearance") == 0
assert all(one(q, "layer") == "Dwgs.User" for q in many(board, "gr_text"))
cuts = many(board, "gr_circle")
center = row(cuts[0], "center")
assert all(row(c, "center") == center and one(c, "layer") == "Edge.Cuts" for c in cuts)
inner, outer = sorted(dist(center, row(c, "end")) for c in cuts)
nets = {i: n for _, i, n in many(board, "net") if i}
front, back = "F.Cu", "B.Cu"
cu, net, side, pads, ends, holes, barrels = {}, {}, {}, {}, {}, {}, {}
masks, pastes, dots, leads = [], [], [], []
lands, paste_inset, offsets, spill = [], [], [], []


def add(key, item, layer, shape):
    assert key not in cu and shape.is_valid
    cu[key], side[key], net[key] = shape, layer, nets[one(item, "net")]


for fp in many(board, "footprint"):
    x, y = row(fp, "at")
    ref, = [s[2] for s in many(fp, "fp_text") if str(s[1]) == "reference"]
    layer = one(fp, "layer")
    for pad in many(fp, "pad"):
        key = ref + "." + pad[1]
        dx, dy = row(pad, "at")
        a, b = x+dx, y+dy
        w, h = row(pad, "size")
        if str(pad[3]) == "custom":
            assert row(pad, "layers") == [front] and layer == front
            assert str(one(row(pad, "options"), "anchor")) == "rect"
            primitive, = row(pad, "primitives")
            assert str(primitive[0]) == "gr_poly"
            shape = poly(primitive, a, b)
            anchor = box(a-w/2, b-h/2, a+w/2, b+h/2)
            check(shape.covers(anchor), key + " anchor extends past custom polygon")
            shape = shape.union(anchor)
        else:
            assert str(pad[3]) == "circle" and w == h and layer == back
            assert row(pad, "layers") == [back, "B.Mask"]
            shape = disk((a, b), w/2)
            leads.append(shape)
        add(key, pad, layer, shape)
        pads[key] = net[key]
        check(net[key] == row(pad, "net")[1], key + " net ID/name mismatch")
    if layer == front:
        marks = {"F.Mask": [], "F.Paste": [], "F.SilkS": []}
        for mark in many(fp, "fp_poly"):
            marks[one(mark, "layer")].append(poly(mark, x, y))
        m, p, d = marks.values()
        assert len(m) == len(p) == 4 and len(d) == 1
        keys = [ref + "." + str(i) for i in range(1, 5)]
        for k in keys:
            # Independent board/footprint rounding at six decimals can move
            # an edge by one nanometre. Flag any excess beyond two nanometres.
            mm = [o for o in m if cu[k].buffer(0.000002).covers(o)]
            pp = [o for o in p if cu[k].covers(o)]
            check(len(mm) == len(pp) == 1, k + " aperture count/coverage")
            if len(mm) == len(pp) == 1:
                aperture, stencil = mm[0], pp[0]
                spill.append(max(Point(pt).distance(cu[k]) for pt in aperture.exterior.coords))
                check(aperture.covers(stencil), k + " paste beyond mask")
                lands.append(cu[k].boundary.distance(aperture))
                paste_inset.append(aperture.boundary.distance(stencil))
                offsets.append(aperture.centroid.distance(stencil.centroid))
        check(min(keys, key=lambda k: cu[k].distance(d[0])) == keys[0], ref + " polarity dot")
        masks.extend(m)
        pastes.extend(p)
        dots.extend(d)

expected = {f"W{i}.1": n for i, n in enumerate(["K1", "K4", "IR_5V", "K3", "K2"], 1)}
for i in range(1, 9):
    pair = (i+1)//2
    anode, cathode = ("IR_5V", f"MID{pair}") if i % 2 else (f"MID{pair}", f"K{pair}")
    for pin in range(1, 5):
        expected[f"D{i}.{pin}"] = cathode if pin == 1 else anode
check(pads == expected, "Pad map differs at " + str(sorted(pads.items() ^ expected.items())))
for i, seg in enumerate(many(board, "segment"), 1):
    key = f"T{i}"
    a, b, r = row(seg, "start"), row(seg, "end"), one(seg, "width")/2
    assert a != b and r > 0
    add(key, seg, one(seg, "layer"), LineString([a, b]).buffer(r, quad_segs=96))
    ends[key] = (a, b, r)
for i, via in enumerate(many(board, "via"), 1):
    c, r, h = row(via, "at"), one(via, "size")/2, one(via, "drill")/2
    assert row(via, "layers") == [front, back] and r > h > 0
    holes[i] = disk(c, h)
    barrels[i] = (f"V{i}F", f"V{i}B", r-h)
    for layer in (front, back):
        add(f"V{i}" + layer[0], via, layer, disk(c, r))

# Subtract every drill before testing physical contact. Pair the two annuli
# only across their plated barrel. Require positive-area same-layer overlap.
drills = union_all(list(holes.values()))
g = {k: set() for k in cu}


def connect(a, b):
    g[a].add(b)
    g[b].add(a)


for k in cu:
    cu[k] = cu[k].difference(drills)
    check(cu[k].geom_type == "Polygon" and cu[k].area > 0, k + " drill splits copper")
for f, b, annulus in barrels.values():
    connect(f, b)
gaps = {}
for layer in (front, back):
    keys = [k for k in cu if side[k] == layer]
    tree = STRtree([cu[k] for k in keys])
    for i, k in enumerate(keys):
        for j in tree.query(cu[k], predicate="intersects"):
            if j > i:
                other = keys[j]
                check(net[k] == net[other], f"short {k}/{other}")
                if net[k] == net[other] and cu[k].intersection(cu[other]).area > 1e-9:
                    connect(k, other)
    groups = [union_all([cu[k] for k in keys if net[k] == n]) for n in {net[k] for k in keys}]
    gaps[layer] = gap(groups)
via_ends = 0
for k, (a, b, r) in ends.items():
    for endpoint in (a, b):
        # A track ending at a via center can have its entire cap drilled
        # away. Require a positive-area join to that exact plated annulus.
        through = [i for i, hole in holes.items() if hole.covers(Point(endpoint))]
        if through:
            i, = through
            via_ends += 1
            check(barrels[i][int(side[k] == back)] in g[k], f"{k} missed via {i}")
            continue
        area = disk(endpoint, r).intersection(cu[k])
        check(any(area.intersection(cu[n]).area > 1e-9 for n in g[k]),
              f"{k} unconnected end {endpoint}")
counts = Counter()
seen = set()
for k in cu:
    if k in seen:
        continue
    counts[net[k]] += 1
    stack = [k]
    while stack:
        node = stack.pop()
        if node not in seen:
            seen.add(node)
            stack.extend(g[node] - seen)
check(counts == Counter(nets.values()), "Disconnected groups " + str(counts))
inside = min(Point(center).distance(p) for p in cu.values()) - inner
outside = outer - max(dist(center, pt) for p in cu.values() for pt in p.exterior.coords)
silk = union_all(dots).distance(union_all(masks))
via_gap = drills.distance(union_all(masks+leads))
check(min(inside, outside, silk, via_gap, *gaps.values()) > 0, "Edge, silk, drill or net overlap")
check(min(lands) >= 0.085 and min(inside,outside) >= 0.50 and min(gaps.values()) >= 0.24, 'Ring clearance below Rev F allowance')
lines.extend([
    f"{len(pads)} pads | {len(ends)} tracks | {len(ends)*2} track ends ({via_ends} in drills) | {len(holes)} plated vias",
    "Physical groups per net after drilling: " + ", ".join(f"{n}={counts[n]}" for n in nets.values()),
    "Expected pin 1 cathode (dot), 2/3/4 anode. Four IR_5V > odd D > MID > even D > K paths.",
    "Expected rear W1 to W5: K1, K4, IR_5V, K3, K2.",
    f"Minimum unlike-net gap F {gaps[front]:.4f}, B {gaps[back]:.4f}. Inner/outer edge {inside:.4f}/{outside:.4f}.",
    f"Min annular ring {min(v[2] for v in barrels.values()):.4f}, drill to aperture {via_gap:.4f}.",
    f"{len(masks)} front openings, {len(pastes)} paste polygons, {len(leads)} rear openings.",
    f"Min mask web F {gap(masks):.4f}, B {gap(leads):.4f}. Dot to opening {silk:.4f}.",
    f"Min copper around opening {min(lands):.4f}, paste inset {min(paste_inset):.4f}, max mask/paste center error {max(offsets):.6f}.",
    f"Max aperture corner overhang {max(spill):.7f} (coordinate tolerance 0.000002).",
    "Confirm mask registration allowance and exact land geometry with manufacturer.",
    "Screen only. Nominal geometry, round features approximated with 384 sides. Assumes plated vias.",
    "Confirm package polarity, via tenting, stencil, tolerances and limits with supplier. Native KiCad DRC pending.",
    f"{len(issues)} geometry or connectivity failures", *issues
])
report = "\n".join(lines) + "\n"
(root / "ring-recheck.txt").write_text(report, encoding="utf-8")
print(report, end="")
raise SystemExit(bool(issues))
