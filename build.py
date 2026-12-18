from geometry import *
import cadquery as c, csv, json, os
from itertools import combinations
from shapely.geometry import Polygon
from shapely.affinity import rotate, translate

for d in ["cad", "mesh", "data"]:
    os.makedirs(d, exist_ok=True)


def box(w, h, z, t, r, x=0, y=0):
    return (
        c.Workplane("XY", origin=(x, y, z))
        .box(w, h, t, centered=(True, True, False))
        .edges("|Z")
        .fillet(r)
    )


def cyl(x, y, z, d, t):
    return c.Workplane("XY", origin=(x, y, z)).circle(d / 2).extrude(t)


def ring(x, z, d, inside, t):
    return cyl(x, 0, z, d, t).cut(cyl(x, 0, z - 1, inside, t + 2))


def port(s, x, d, l):
    return c.Workplane("YZ", origin=(s * x, 16 * s, 32)).circle(d / 2).extrude(l * s)


def table(name, rows):
    with open("data/" + name + ".csv", "w", newline="") as f:
        csv.writer(f).writerows(rows)


body = box(W, H, 0, 48, R).cut(box(160, 110, 16, 34, 16))
body = body.cut(box(174, 124, 46, 4, 23).cut(box(168, 118, 45, 6, 20)))
lid = box(W, H, 48, 18, R)
log = [
    [
        "part",
        "feature",
        "entry_face",
        "X_mm",
        "Y_mm",
        "Z_mm",
        "diameter_mm",
        "depth_mm",
        "direction",
    ]
]
for j, (x, y) in enumerate(bolts, 1):
    body = body.cut(cyl(x, y, 25, 5, 24))
    lid = lid.cut(cyl(x, y, 47, 6.6, 20)).cut(cyl(x, y, 59, 11.5, 8))
    for code, z, d, h in [
        ("H01", 48, 5, 23),
        ("H02", 66, 6.6, 18),
        ("H02", 66, 11.5, 7),
    ]:
        log.append([code, "B%02d" % j, "top", x, y, z, d, h, "-Z"])
for j, (x, y) in enumerate(pins, 1):
    body = body.cut(cyl(x, y, 35, 6, 15))
    lid = lid.cut(cyl(x, y, 47, 6, 10))
    log.extend(
        [
            ["H01", "P" + str(j), "top", x, y, 48, 6, 13, "-Z"],
            ["H02", "P" + str(j), "bottom", x, y, 48, 6, 9, "+Z"],
        ]
    )
for x, y in pockets:
    lid = lid.cut(box(74, 22, 62, 6, 9, x, y))
for s in [-1, 1]:
    body = body.cut(port(s, 77, 10, 30)).cut(port(s, 101, 18, 6))
    for d, h in [(10, 24), (18, 3)]:
        log.append(
            [
                "H01",
                "service",
                "side",
                104 * s,
                16 * s,
                32,
                d,
                h,
                "-X" if s == 1 else "+X",
            ]
        )
parts = {}


def add(name, obj, color, role):
    sh = obj.val()
    assert sh.isValid() and len(sh.Solids()) == 1, name
    parts[name] = (sh, color, role)


for j, (x, d, D, h, b, n) in enumerate(axes):
    body = body.cut(cyl(x, 0, -1, b, 18)).cut(cyl(x, 0, 16 - h, D, h + 1))
    lid = lid.cut(cyl(x, 0, 47, b, 20)).cut(cyl(x, 0, 47, D, h + 1))
    log.extend(
        [
            ["H01", "A" + str(j + 1), "pocket", x, 0, 16, D, h, "-Z"],
            ["H01", "A" + str(j + 1), "pocket", x, 0, 16, b, 16, "-Z"],
            ["H02", "A" + str(j + 1), "bottom", x, 0, 48, D, h, "+Z"],
            ["H02", "A" + str(j + 1), "bottom", x, 0, 48, b, 18, "+Z"],
        ]
    )
    for suffix, z in [("L", 16 - h), ("U", 48)]:
        add(
            "R%d%s" % (j + 1, suffix),
            ring(x, z, D, d, h),
            "#556575",
            "bearing envelope",
        )
    gear = c.Workplane("XY", origin=(x, 0, 23)).polyline(profile(n)).close().extrude(18)
    if j:
        gear = gear.rotate((x, 0, 0), (x, 0, 1), 180 / n)
    shaft = cyl(x, 0, [2, -28][j], d, [90, 62][j] - [2, -28][j])
    gear = gear.union(shaft).union(cyl(x, 0, 16, d + 4, 32))
    add(
        "G%d" % (j + 1),
        gear,
        ["#da8c39", "#418d97"][j],
        "integral gear shaft reference",
    )
add("H01", body, "#abbac5", "CNC housing")
add("H02", lid, "#91a7b5", "CNC cover")
for i, (x, y) in enumerate(pins):
    add("P%d" % (i + 1), cyl(x, y, 36, 6, 20), "#bdad85", "alignment pin envelope")
table("features", log)
table(
    "pockets",
    [
        [
            "part",
            "feature",
            "X",
            "Y",
            "Z_entry",
            "width",
            "length_Y",
            "corner_R",
            "depth",
        ],
        ["H01", "cavity", 0, 0, 48, 160, 110, 16, 32],
        ["H01", "groove_outer", 0, 0, 48, 174, 124, 23, 2],
        ["H01", "groove_inner_island", 0, 0, 48, 168, 118, 20, 2],
    ]
    + [["H02", "relief", x, y, 66, 74, 22, 9, 4] for x, y in pockets],
)
assy = c.Assembly(name="AX72")
bom = [["id", "function", "mm3", "color"]]
for name, (sh, color, role) in parts.items():
    print(name, round(sh.Volume()), flush=True)
    assy.add(
        sh,
        name=name,
        color=c.Color(*[int(color[i : i + 2], 16) / 255 for i in [1, 3, 5]]),
    )
    bom.append([name, role, round(sh.Volume(), 3), color])
    sh.exportStl(
        "mesh/" + name + ".stl", tolerance=0.025, angularTolerance=0.15, relative=False
    )
    if name.startswith("H"):
        c.exporters.export(sh, "cad/" + name + ".step")
        obj = c.importers.importStep("cad/" + name + ".step").val()
        assert obj.isValid() and abs(obj.Volume() - sh.Volume()) < 0.01
        for z in [2, 12, 32, 47] if name == "H01" else [50, 58.5, 64]:
            c.exporters.export(
                c.Workplane("XY").add(sh).section(z), "cad/%s_Z%s.dxf" % (name, z)
            )
table("bom", bom)
assy.export("cad/AX72.step")
print("step written", flush=True)
re = c.importers.importStep("cad/AX72.step").val()
assert re.isValid() and len(re.Solids()) == len(parts)
vol = abs(re.Volume() - sum(v[0].Volume() for v in parts.values()))
assert vol < 0.1
checks = []
for (a, (sa, *_)), (b, (sb, *_)) in combinations(parts.items(), 2):
    A = sa.BoundingBox()
    B = sb.BoundingBox()
    overlap = 0.0
    if all(
        min(getattr(A, k + "max"), getattr(B, k + "max"))
        - max(getattr(A, k + "min"), getattr(B, k + "min"))
        > 1e-6
        for k in "xyz"
    ):
        overlap = sa.intersect(sb).Volume()
    checks.append([a, b, round(overlap, 8)])
    assert overlap < 0.001, (a, b, overlap)
table("intersections", [["id1", "id2", "common_mm3"]] + checks)
polys = [Polygon(profile(n)) for n in (24, 48)]
out = []
for k in range(121):
    theta = k / 8
    a, b = [
        translate(rotate(p, angle, origin=(0, 0)), xoff=x)
        for p, angle, x in zip(polys, [theta, 3.75 - theta / 2], [-48, 24])
    ]
    out.append([theta, 3.75 - theta / 2, a.intersection(b).area, a.distance(b)])
table("roll", [["input_deg", "output_deg", "intersection_mm2", "distance_mm"]] + out)
report = dict(
    solids=len(parts),
    pairs=len(checks),
    step_volume_error_mm3=vol,
    samples=len(out),
    max_profile_overlap_mm2=max(row[2] for row in out),
    minimum_profile_gap_mm=min(row[3] for row in out),
)
print(report)
json.dump(report, open("data/verification.json", "w"), indent=2)
