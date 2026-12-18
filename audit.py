"""Cross-check exported hole axes and diameters against imported analytic STEP faces."""

import cadquery as cq
from OCP.BRepAdaptor import BRepAdaptor_Surface
import glob, csv, json, ezdxf

matches = []
for name in ["H01", "H02"]:
    solid = cq.importers.importStep("cad/" + name + ".step").val()
    faces = []
    for f in solid.Faces():
        if f.geomType() != "CYLINDER":
            continue
        surf = BRepAdaptor_Surface(f.wrapped).Cylinder()
        faces.append(
            (
                surf.Location().Coord(),
                surf.Axis().Direction().Coord(),
                surf.Radius() * 2,
                f.BoundingBox(),
            )
        )
    for r in csv.DictReader(open("data/features.csv")):
        if r["part"] != name:
            continue
        p = [float(r[k + "_mm"]) for k in "XYZ"]
        axis = 2 if r["direction"].endswith("Z") else 0
        count = 0
        for xyz, u, d, b in faces:
            if abs(u[axis]) < 0.99999 or abs(d - float(r["diameter_mm"])) > 1e-5:
                continue
            if max(abs(xyz[k] - p[k]) for k in range(3) if k != axis) > 1e-5:
                continue
            k = "xyz"[axis]
            bot = getattr(b, k + "min")
            top = getattr(b, k + "max")
            end = p[axis] + (1 if r["direction"].startswith("+") else -1) * float(
                r["depth_mm"]
            )
            if abs(end - (top if r["direction"][0] == "+" else bot)) < 1e-5:
                count += 1
        assert count == 1, (r, count)
        matches.append(r)
checks = {}
for f in sorted(glob.glob("cad/*.dxf") + glob.glob("data/*.dxf")):
    doc = ezdxf.readfile(f)
    assert doc.units == 4 and not doc.audit().errors
    checks[f] = len(doc.modelspace())
assert len(matches) == 52
print(len(matches), checks)
json.dump(
    dict(axis_diameter_and_end_plane_matches=len(matches), dxf_entities=checks),
    open("data/audit.json", "w"),
    indent=2,
)
