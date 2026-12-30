"""Pass28: sculptural keep elevation and functional command-room detail."""
from __future__ import annotations
from architecture import *

def ravencrag(v):
    # Deeply layered south elevation: stepped engaged buttresses flank the
    # existing central entrance and remain outside its authored clear span.
    for side in (-1, 1):
        for xoff, rise in ((0, 0), (1, 3), (2, 6)):
            x = side * (11 + xoff)
            for y in range(2 + rise, 27 - rise // 2):
                v.box(x, y, 4, x, y, 5, SLATE if y % 5 else IVORY)
            v.box(x-1, 2+rise, 4, x+1, 2+rise, 6, DARK)
            v.box(x-1, 27-rise//2, 4, x+1, 27-rise//2, 6, CUT)
        # Recessed-looking stained lancets sit on the exterior plane, with
        # two stone reveals and a projecting hood; no openings are cut.
        for cx, y0, y1 in ((side*7, 7, 17), (side*7, 19, 25)):
            v.box(cx-2, y0, 4, cx+2, y1, 4, DARK)
            v.box(cx-1, y0+1, 5, cx+1, y1-1, 5, "red_stained_glass")
            for x in (cx-2, cx+2): v.box(x, y0, 4, x, y1, 5, IVORY)
            for y in (y0, y0+4, y1): v.box(cx-2, y, 4, cx+2, y, 5, CUT)
            v.box(cx-3, y1+1, 3, cx+3, y1+1, 6, DARK)
            v.set(cx, y1+2, 4, GOLD)
        # Small side-facing watch bays make the keep read as a fortress, not
        # a plain central box; openings stay on the outer face only.
        x = side*16
        for z in (9, 16, 23):
            v.box(x, 8, z-2, x, 20, z+2, DARK)
            v.box(x+side, 9, z-1, x+side, 19, z+1, "red_stained_glass")
            v.box(x+side, 7, z-3, x+side, 7, z+3, CUT)
            v.box(x+side, 21, z-3, x+side, 21, z+3, CUT)
            for y in (7, 14, 21): v.box(x, y, z-3, x, y, z+3, IVORY)
    # A shield-shaped command crest and a stepped parapet break the roof's
    # long line with a distinct central landmark.
    for dx in range(-5, 6):
        span = 5 - abs(dx)
        for dy in range(-4, 5):
            if dx*dx + dy*dy <= 25:
                v.box(dx, 34+dy, 3, dx, 34+dy, 4,
                      GOLD if (dx+dy) % 4 == 0 else "red_stained_glass" if abs(dx) <= 1 else SLATE)
    v.box(-7, 29, 4, 7, 29, 6, CUT)
    v.box(-5, 30, 4, 5, 30, 6, IVORY)
    for x in (-7, 7):
        v.box(x-1, 30, 4, x+1, 33, 6, SLATE)
        v.set(x, 34, 5, GOLD)
    # Inside the command floor, a map desk, archive cases, and command lamps
    # give the room differentiated use without crossing the existing spiral.
    for z in (8, 22):
        v.box(-7, 15, z, -4, 15, z+2, WOOD)
        v.box(-6, 16, z, -5, 16, z+2, CUT)
        v.set(-5, 17, z+1, LIGHT)
        v.box(4, 15, z, 7, 15, z+2, WOOD)
        for x in (4, 7): v.box(x, 16, z, x, 18, z+2, BOOK)
        v.set(5, 16, z+1, GOLD)
