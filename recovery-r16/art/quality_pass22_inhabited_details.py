"""Authored second-pass architectural overlays for six flagship prototypes.

These are deterministic voxel additions only. They preserve the source modules,
profile pins, current loot records, routing policy and native admission status.
No gameplay actors, custom blocks, moving machinery or server features are assumed.
"""
from __future__ import annotations

from architecture import *


def cloudbarley(v):
    # A pass-guild hall now anchors the lower market street between stable and
    # the three high terraces. The central open arcade keeps the entry sightline.
    v.box(-11, 0, 20, 10, 0, 32, CUT)
    v.box(-10, 1, 21, 9, 12, 31, STONE)
    v.box(-8, 1, 23, 7, 10, 29, AIR)
    v.box(-2, 1, 21, 2, 8, 24, AIR)  # broad street-facing portal
    for x in (-9, -5, 5, 8):
        pillar(v, x, 22, 1, 11, COLUMN, TEAL)
        v.box(x-1, 5, 22, x+1, 8, 22, ICE)
        v.box(x-2, 10, 21, x+2, 11, 23, GOLD)
    # Deeply layered civic street facade: paired recessed windows, framed
    # lower arcades, end-buttresses and three contrasting cornice bands.
    for x in (-8, -4, 4, 8):
        v.box(x-1, 3, 31, x+1, 7, 31, DARK)
        v.box(x, 3, 31, x, 6, 31, ICE)
        v.box(x-2, 2, 31, x+2, 2, 31, CUT)
        v.box(x-2, 8, 31, x+2, 8, 31, GOLD)
        v.box(x-2, 4, 30, x+2, 5, 30, IVORY)
    for x in (-10, -5, 0, 5, 10):
        pillar(v, x, 31, 1, 12, COLUMN, TEAL)
        v.box(x-2, 11, 30, x+2, 12, 32, CUT)
    for y, trim in ((1, GOLD), (3, IVORY), (8, COPPER), (12, CUT)):
        v.box(-11, y, 31, 10, y, 32, trim)
    # Main market entrance is a proper recessed double-height portal with
    # side benches, lamp brackets and a readable central civic seal.
    v.box(-3, 1, 20, 3, 8, 22, AIR)
    arch(v, 0, 1, 20, 4, 8, 1, IVORY, GOLD)
    v.box(-6, 1, 20, -4, 1, 22, WOOD)
    v.box(4, 1, 20, 6, 1, 22, WOOD)
    for x in (-5, 5):
        v.column(x, 20, 2, 6, COLUMN)
        v.set(x, 7, 20, LIGHT)
    mosaic(v, 0, 30, 9, 3, CUT, AMETHYST)
    # Unequal north/south roof pitches give the civic hall a distinct profile.
    for y in range(13, 21):
        w=max(1, 9-(y-13))
        v.box(-10, y, 22-w, -2, y, 22-w+1, TEAL)
        v.box(2, y, 22+w-1, 9, y, 22+w, COPPER)
    v.box(-5, 21, 12, 4, 21, 32, CUT)
    for x in (-6, 5):
        pillar(v, x, 26, 1, 12, LOG, IVORY)
        v.box(x-2, 8, 25, x+2, 9, 27, WOOD)
    # Inhabited council room: long meeting table, wall map and a private loft.
    v.box(-5, 1, 25, 4, 1, 28, WOOD)
    for x in (-3, 0, 3): v.set(x, 2, 26, GOLD if x==0 else BOOK)
    v.box(-8, 4, 30, -5, 8, 30, BOOK)
    v.box(5, 5, 24, 7, 8, 28, WOOD)
    v.box(-8, 6, 23, -5, 6, 29, CUT)
    for x in (-7, -5, 5, 7):
        v.column(x, x//3+26, 12, 16, COLUMN)
    v.box(-7, 12, 25, 7, 12, 29, CUT)
    # High-pass bell frame is attached to the guild roof, not a freestanding prop.
    v.box(-1, 21, 27, 1, 24, 29, LOG)
    v.box(-3, 22, 28, 3, 22, 28, COPPER)
    v.set(0, 21, 28, GOLD)
    finial(v, 0, 28, 24, TEAL)


def moonrift(v):
    # Extend the east upper ambulatory into a real lunar observatory loggia.
    # It docks to the existing cliff gallery at x=24 and keeps the nave clear.
    v.box(23, 16, 5, 32, 16, 15, CUT)
    v.box(24, 17, 6, 31, 23, 14, AIR)
    v.box(23, 17, 5, 23, 24, 15, STONE)
    for z in (6, 10, 14):
        pillar(v, 30, z, 17, 29, COLUMN, TEAL)
        v.box(29, 21, z-1, 29, 25, z+1, ICE)
        v.box(29, 16, z-1, 31, 16, z+1, GOLD)
    # Layered half-dome with a deliberate open viewing aperture to the valley.
    for y in range(24, 33):
        r=max(2, round(7*(1-((y-24)/10)**2)**0.5))
        v.octagon(27, 10, y, y, r, PURPLE if y%2 else IVORY, max(0, r-2))
        # Keep the inner support pier intact; the narrow aperture is offset
        # to the outermost two cells, so the dome remains six-face connected.
        v.box(31, y, 8, 32, y, 12, AIR)
    v.octagon(27, 10, 33, 33, 3, CUT)
    finial(v, 27, 10, 34, GOLD)
    # Three distinct interpretive stations (chart, lens, star clock), not a
    # repeated ring of decor; a carved floor compass makes the room legible.
    mosaic(v, 27, 10, 17, 4, CUT, AMETHYST)
    v.box(25, 18, 7, 27, 18, 8, WOOD); v.set(26, 19, 8, BOOK)
    v.box(29, 18, 12, 30, 20, 13, COPPER); v.set(30, 21, 13, LIGHT)
    v.box(25, 18, 12, 27, 18, 13, CUT); v.set(26, 19, 13, GOLD)
    # A recessed rain-chain arcade links the terrace to the temple's outer rib.
    for x in (24, 27, 30):
        v.column(x, 15, 13, 16, COLUMN)
        v.box(x-1, 14, 14, x+1, 14, 16, TEAL)
    v.box(23, 16, 14, 30, 16, 16, CUT)


def sunring(v):
    # Distinguish the ceremonial, judge, service and champion sectors without
    # extending into spectator approach clearances. Relief is face-mounted on
    # the existing red towers and their connected entrance elevation.
    for x, h in ((-8, 20), (8, 24)):
        # Ribbed tower corners, paired lantern niches, and a stepped cap.
        for dx in (-4, 4):
            for z in (-30, -22):
                pillar(v, x+dx, z, 4, h, COLUMN, COPPER)
                v.box(x+dx-1, 8, z, x+dx+1, 12, z, ICE)
                v.box(x+dx-2, 7, z-1, x+dx+2, 7, z+1, CUT)
        for y in range(h+2, h+8):
            r=max(1, 4-(y-h-2))
            v.octagon(x, -26, y, y, r, TEAL if y%2 else IVORY, max(0,r-2))
        finial(v, x, -26, h+8, GOLD)
    # The judges' side is marked by a distinctive open, cross-braced canopy
    # attached directly to the ring parapet; it does not close the walkway.
    for x in (20, 24):
        pillar(v, x, 12, 9, 16, COLUMN, TEAL)
        v.box(x-1, 16, 10, x+1, 16, 14, GOLD)
        v.box(x, 12, 10, x, 15, 14, CUT)
    v.box(19, 17, 10, 25, 17, 14, IVORY)


def silversong(v):
    # Distinct back-of-house complex on the north (stage) side: prop workshop,
    # costume fitting, and a rehearsal loft, joined by short explicit doors.
    # Existing stage is z=-22..-8, leaving north edge z<-24 available.
    v.box(-20, 0, -32, 20, 0, -24, CUT)
    # workshop, two tall bays with different roof profiles and central passage
    v.box(-19, 1, -31, -3, 11, -25, BRICK)
    v.box(-18, 1, -30, -4, 10, -26, AIR)
    v.box(-3, 1, -29, 3, 6, -26, AIR)
    for x in (-18, -11, -4):
        pillar(v, x, -30, 1, 11, COLUMN, COPPER)
        v.box(x-1, 6, -31, x+1, 9, -31, BOOK)
    for y in range(12, 18):
        r=max(1, 6-(y-12))
        v.box(-19, y, -28-r, -3, y, -28-r+1, TEAL)
        v.box(-19, y, -28+r-1, -3, y, -28+r, CUT)
    v.box(-15, 18, -31, -7, 18, -25, GOLD)
    # fitting rooms and mirror bays are open, not solid backstage boxes
    v.box(4, 1, -31, 19, 10, -25, SLATE)
    v.box(5, 1, -30, 18, 9, -26, AIR)
    for x in (7, 11, 15):
        v.box(x, 1, -29, x, 6, -29, WOOD)
        v.box(x-1, 2, -30, x+1, 5, -30, PURPLE)
        v.box(x-1, 7, -29, x+1, 8, -29, GOLD)
    v.box(5, 1, -27, 7, 4, -25, AIR)
    # upper rehearsal deck projects over the work bays on visible brackets.
    v.box(-3, 11, -32, 19, 11, -24, CUT)
    for x in (0, 5, 10, 15):
        pillar(v, x, -31, 1, 11, LOG, IVORY)
        v.box(x-1, 12, -30, x+1, 14, -30, WOOD)
    v.box(-1, 12, -28, 17, 12, -26, WOOD)
    for x in range(0, 18, 3): v.set(x, 13, -27, GOLD if x%2 else BOOK)
    # Tie the annex into the auditorium's backstage door without blocking it.
    v.box(-5, 1, -24, 5, 4, -23, IVORY)


def deepglass(v):
    # Turn the exposed monolithic plinth into visible cut strata: recessed
    # extraction mouths, alternating retaining ribs, and mineral galleries.
    # No solid core/footing is removed, so existing building support remains.
    # Deep, framed south adit is a genuinely excavated opening in the plinth.
    v.box(-8, -32, -31, 8, -22, -31, AIR)
    for x in (-9, 9):
        v.column(x, -31, -34, -21, COLUMN)
        v.box(x-1, -24, -32, x+1, -23, -30, COPPER)
    v.box(-9, -21, -32, 9, -21, -30, CUT)
    # Sculpted mine-guild entrance on the broad visible plinth face. The
    # three-block recess and layered arch turn the slab into an inhabited
    # extraction facade instead of a featureless cube.
    v.box(-12, -34, -31, 12, -22, -31, AIR)
    v.box(-12, -34, -30, 12, -23, -29, AIR)
    arch(v, 0, -34, -31, 13, 13, 1, IVORY, COPPER)
    for x in (-14, 14):
        pillar(v, x, -31, -34, -18, COLUMN, TEAL)
        v.box(x-1, -28, -32, x+1, -25, -30, AMETHYST if x<0 else PRISM)
    # Full-height exterior ribs divide the oversized foundation into readable
    # geological bays. Projecting courses sit beside (not across) the portal,
    # avoiding a cosmetic “doorway painted over a cube” treatment.
    for x in (-35, -27, -19, 19, 27, 35):
        v.box(x-1, -34, -33, x+1, -1, -30, SLATE)
        for y in (-32, -24, -16, -8, -1):
            v.box(x-2, y, -34, x+2, y, -29, CUT if y%2 else IVORY)
        for y in (-29, -21, -13, -5):
            v.box(x-1, y, -34, x+1, y+2, -33, AMETHYST if x<0 else PRISM)
    for y, trim in ((-33, CUT), (-22, IVORY), (-11, COPPER), (-1, GOLD)):
        for a,b in ((-38,-15),(15,38)):
            v.box(a, y, -33, b, y+1, -29, trim)
    # Four actual survey bays are cut into the ribs, with recessed glazing and
    # sill/hood detail; the repeated rhythm follows the mine's level changes.
    for x,y in ((-31,-27),(-23,-17),(23,-27),(31,-17)):
        v.box(x-1, y, -34, x+1, y+4, -32, DARK)
        v.box(x, y+1, -34, x, y+3, -34, ICE)
        v.box(x-2, y-1, -34, x+2, y-1, -31, COPPER)
        v.box(x-2, y+4, -34, x+2, y+4, -31, CUT)
    # Heavy ore-lift lintel, ledge and paired embedded gear medallions.
    v.box(-16, -18, -32, 16, -17, -29, CUT)
    for x in (-10, 10):
        v.octagon(x, -31, -20, -20, 4, COPPER, 2)
        v.set(x, -20, -31, GOLD)
        v.set(x, -19, -31, LIGHT)
    # Three exposed horizontal ore seams and inset survey plaques break the
    # slab's uniform face while keeping its load-bearing interior untouched.
    for y, material in ((-29, SLATE), (-24, COPPER), (-18, MOSS)):
        for x in range(-35, 36, 2):
            if (x+y)%5 and not (-12<=x<=12 and y in (-29, -24)):
                v.set(x, y, -31, material if x%3 else AMETHYST)
        for x in (-34, 34):
            v.box(x, y-1, -31, x, y+1, -30, IVORY)
    # Broad layered arch frames the lower entrance; contrasting bands make
    # extraction levels legible from outside rather than adding detached props.
    for x in range(-11, 12):
        y=-22+round(5*(1-(x/11)**2))
        v.set(x, y, -31, GOLD if x%4==0 else CUT)


def tidebreak(v):
    # Give the harbor skyline a landmark customs signal tower and inhabited
    # public quay. New structure sits ashore (z<=-25); sealed basin untouched.
    v.box(30, 4, -31, 40, 4, -25, CUT)
    # continuous landing to the customs-side paved street (source cell is
    # confirmed at x=29,z=-25); the tower no longer hangs off a one-cell edge.
    v.box(29, 4, -28, 30, 4, -25, CUT)
    v.box(31, 5, -30, 39, 18, -26, STONE)
    v.box(32, 5, -29, 38, 17, -27, AIR)
    v.box(34, 5, -27, 36, 8, -25, AIR)
    for x in (32, 38):
        for z in (-29, -27): pillar(v, x, z, 5, 18, COLUMN, COPPER)
    for y in range(19, 27):
        r=max(1, 5-(y-19))
        v.box(31, y, -28-r, 39, y, -28-r+1, TEAL)
        v.box(31, y, -28+r-1, 39, y, -28+r, IVORY)
    v.box(33, 27, -31, 37, 27, -25, CUT)
    v.octagon(35, -28, 28, 34, 5, IVORY, 3)
    v.octagon(35, -28, 28, 33, 4, AIR, 2)
    v.column(31, -28, 18, 34, COLUMN)
    v.box(31, 34, -28, 35, 34, -28, COLUMN)
    for x, z in ((31, -28), (39, -28), (35, -32), (35, -24)):
        pillar(v, x, z, 28, 35, COLUMN, TEAL)
    # Keep the center aperture clear; the finial is tied to the connected
    # arch beam and does not rely on an isolated decorative light voxel.
    finial(v, 35, -28, 35, GOLD)
    # Open customs promenade and covered ledger arcade: civic frontage, not
    # another warehouse; aligned to the northern public street at z=-25.
    v.box(12, 4, -29, 29, 4, -25, WOOD)
    for x in (13, 18, 23, 28):
        pillar(v, x, -28, 5, 12, COLUMN, GOLD)
        v.box(x-1, 13, -29, x+1, 13, -25, CUT)
    v.box(12, 14, -30, 29, 14, -24, CUT)
    v.box(14, 5, -27, 16, 8, -26, BOOK)
    v.box(20, 5, -28, 23, 5, -26, WOOD)
    v.box(21, 6, -27, 22, 7, -27, GOLD)
    for x in (14, 18, 23, 28): v.set(x, 5, -25, LANTERN)

