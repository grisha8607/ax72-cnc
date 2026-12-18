from math import *

W, H, R = 208, 156, 15
axes = [(-48, 12, 32, 10, 18, 24), (24, 20, 42, 12, 26, 48)]
bolts = [
    (x, s * (66 if abs(x) == 92 else 68))
    for s in (-1, 1)
    for x in (-92, -46, 0, 46, 92)
] + [(-92, 0), (92, 0)]
pins = [(-94, 33), (94, -33)]
pockets = [(x, y) for x in (-42, 42) for y in (-40, 40)]


def profile(n):
    rp = n
    rb = rp * cos(radians(20))
    ra = rp + 2
    rf = rp - 2.5

    def a(r):
        u = acos(rb / max(rb, r))
        return (
            pi / (2 * n) + (tan(radians(20)) - radians(20)) - (tan(u) - u) - 0.04 / rp
        )

    pts = []
    for j in range(n):
        mid = 2 * pi * j / n

        def put(r, t):
            pts.append((r * cos(mid + t), r * sin(mid + t)))

        put(rf, -a(rf))
        low = max(rb, rf)
        for i in range(0 if low > rf else 1, 9):
            r = low + (ra - low) * i / 8
            put(r, -a(r))
        put(ra, 0)
        for i in reversed(range(0 if low > rf else 1, 9)):
            r = low + (ra - low) * i / 8
            put(r, a(r))
        put(rf, a(rf))
        put(rf, pi / n)
    return pts
