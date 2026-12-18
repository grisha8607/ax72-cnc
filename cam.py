"""Planar coverage study. No lead-in, links, depth passes or machine commands."""

from shapely.geometry import box
from shapely.ops import unary_union
import csv, json, math, ezdxf

r = 6


def shape(delta):
    a = 16 - delta
    return (
        box(-64, -39, 64, 39).buffer(a, quad_segs=96)
        if a > 0
        else box(-80 + delta, -55 + delta, 80 - delta, 55 - delta)
    )


paths = [shape(6.4 + j * 5).exterior for j in range(10)][::-1]
target = shape(0.4)
sweep = unary_union([p.buffer(r, quad_segs=96) for p in paths])
res = dict(
    tool_radius_mm=r,
    stock_xy_mm=0.4,
    step_mm=5,
    loops=len(paths),
    area_mm2=target.area,
    uncovered_mm2=target.difference(sweep).area,
    outside_nominal_mm2=sweep.difference(shape(0)).area,
    perimeter_sum_mm=sum(p.length for p in paths),
)
print(res)
assert res["outside_nominal_mm2"] < 0.01 and res["uncovered_mm2"] < 0.1
json.dump(res, open("data/coverage.json", "w"), indent=2)
doc = ezdxf.new("R2010")
doc.units = 4
for k, p in enumerate(paths):
    doc.modelspace().add_lwpolyline(
        list(p.coords)[:-1], close=True, dxfattribs={"layer": "CHECK_ONLY"}
    )
doc.saveas("data/XY-study.dxf")
