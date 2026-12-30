"""P69: Dawnwater capital's genuinely inhabited upper and lower urban districts.
No external assets, no fluid edits or change to the original native envelope.
"""
from architecture import *
from architecture_study03 import supported_stair

def dawnwater(v):
    from flagship_dawnwater_capital import supported_platform,lancet
    # Northeast civic avenue's low scattered hovels now form a full
    # urban block with connected courts and taller independently usable
    # districts. Public route links to the old northeast plaza.
    supported_platform(v,76,-40,14)
    v.box(67,30,-40,87,30,-34,CUT);v.box(67,31,-40,87,35,-34,AIR)
    v.box(72,30,-47,84,30,-41,IVORY)
    v.box(72,31,-47,84,43,-41,DARK);v.box(73,31,-46,83,42,-42,AIR)
    v.box(76,31,-41,80,36,-40,AIR)
    for x in (72,78,84):
        pillar(v,x,-47,31,44,COLUMN,TEAL)
        v.box(x-1,36,-48,x+1,41,-47,ICE)
        v.box(x-2,35,-48,x+2,35,-47,IVORY)
        v.box(x-2,42,-49,x+2,43,-47,COPPER)
    for x in range(71,86):
        h=45+round(9*(1-abs(x-78)/7));v.box(x,h-2,-48,x,h,-40,TEAL);v.set(x,h+1,-48,GOLD)
    v.box(73,37,-46,83,37,-42,CUT);v.box(73,38,-46,83,41,-42,AIR)
    supported_stair(v,81,-40,81,-47,30,37,1,CUT)
    v.box(80,37,-47,82,37,-46,CUT);v.box(80,38,-47,82,40,-46,AIR)
    supported_stair(v,81,-40,81,-47,30,37,1,CUT)
    v.box(74,38,-45,77,38,-44,WOOD);v.set(75,39,-45,BOOK)
    v.box(75,31,-45,77,31,-44,WOOD);v.set(76,32,-45,AMETHYST)
    v.goal('Northeast university public charter office',78,31,-43)
    v.goal('Northeast upper university manuscript gallery',78,38,-44)
    # Adjacent merchant exchange building differs in spatial plan and
    # silhouette, a vaulted public arcade and tall three-dimensional
    # roof crown. The open civic court remains usable between both halls.
    v.box(79,30,-34,89,30,-27,CUT)
    for x in (80,88):
        for z in (-33,-28):pillar(v,x,z,31,40,COLUMN,GOLD)
    for z in (-33,-28):arch(v,84,31,z,4,8,2,IVORY,COPPER)
    for x in range(78,90):
        h=41+round(7*(1-abs(x-83.5)/6));v.box(x,h-2,-35,x,h,-26,SLATE);v.set(x,h+1,-26,IVORY)
    v.box(81,31,-31,83,31,-29,WOOD);v.set(82,32,-30,GOLD)
    v.goal('Adjacent open exchange public trade counter',84,31,-32)
    # Existing northeast scriptorium gains a genuine upper records
    # floor, so all nearby public buildings are actually inhabited.
    v.box(36,37,-54,42,37,-45,CUT);v.box(36,38,-54,42,41,-45,AIR)
    supported_stair(v,41,-46,41,-53,30,37,1,IVORY)
    v.box(39,37,-54,41,37,-53,CUT);v.box(39,38,-54,41,40,-53,AIR)
    v.box(37,38,-52,39,38,-50,WOOD);v.set(38,39,-51,BOOK)
    v.goal('Existing northeast civic upper records room',39,38,-49)
    # West academy is no longer a chain of tiny disconnected residences:
    # a monumental linked scholarly quarter with its own local plaza,
    # curved arcaded cloister, two connected multi-level halls.
    supported_platform(v,-48,-48,14)
    v.box(-56,30,-60,-46,30,-38,CUT);v.box(-56,31,-60,-46,34,-38,AIR)
    v.box(-46,30,-53,-35,30,-43,CUT)
    v.box(-46,31,-53,-35,42,-43,IVORY);v.box(-45,31,-52,-36,41,-44,AIR)
    v.box(-46,31,-49,-44,36,-46,AIR)
    for z in (-52,-48,-44):
        pillar(v,-35,z,31,43,COLUMN,TEAL);lancet(v,-35,z,34,'x',1,7)
        v.box(-35,33,z-2,-33,33,z+2,COPPER);v.box(-35,41,z-2,-33,41,z+2,CUT)
    for z in range(-54,-41):
        h=44+round(9*(1-abs(z+48)/6));v.box(-47,h-2,z,-34,h,z,TEAL);v.set(-34,h+1,z,GOLD)
    v.box(-44,37,-52,-36,37,-44,CUT);v.box(-44,38,-52,-36,41,-44,AIR)
    supported_stair(v,-38,-44,-38,-51,30,37,1,IVORY)
    v.box(-39,37,-52,-37,37,-51,CUT);v.box(-39,38,-52,-37,40,-51,AIR)
    v.box(-43,38,-50,-41,38,-48,WOOD);v.set(-42,39,-49,BOOK)
    v.box(-43,31,-51,-41,31,-49,WOOD);v.set(-42,32,-50,AMETHYST)
    v.goal('West outer academy lower public reading room',-40,31,-47)
    v.goal('West outer academy upper rare atlas gallery',-40,38,-49)
    # Grand front of the scholarly court, raised arched garden veranda.
    for z in range(-60,-43,4):
        for x in (-57,-55):pillar(v,x,z,31,39,COLUMN,COPPER)
        v.box(-58,39,z-1,-54,40,z+1,IVORY)
    v.box(-58,40,-61,-54,41,-43,TEAL)
    v.box(-56,31,-55,-55,31,-53,WOOD);v.set(-56,32,-54,LANTERN)
    v.goal('West academy archive cloister public bench',-52,31,-53)
    # Under the outer eastern platform, a real lower cliff-front city
    # street carved into stone at y20. Three-dimensional pale arches and
    # colorful recessed windows break the previously blank terrace mass.
    v.box(83,20,-16,95,20,6,CUT);v.box(84,21,-15,94,27,5,AIR)
    v.box(96,20,-16,96,20,6,IVORY)
    for z in (-13,-7,-1,5):
        pillar(v,95,z,21,28,COLUMN,TEAL)
        v.box(95,23,z-1,96,26,z+1,ICE)
        v.box(95,22,z-2,97,22,z+2,COPPER)
        v.box(95,27,z-2,97,28,z+2,IVORY)
        v.box(92,21,z-1,93,21,z+1,WOOD);v.set(93,22,z,BOOK if z<0 else AMETHYST)
        v.line((92,15,z),(95,20,z),COLUMN,1)
    supported_stair(v,86,0,86,-10,30,20,1,CUT)
    v.box(85,20,-12,87,20,-10,CUT);v.box(85,21,-12,87,23,-10,AIR)
    v.box(84,30,0,87,30,3,CUT);v.box(84,31,0,87,33,3,AIR)
    supported_stair(v,86,0,86,-10,30,20,1,CUT)
    v.goal('Eastern lower suspended market artisan street',90,21,-9)
    v.goal('Eastern lower suspended market customs seat',90,21,2)
    # West harbor living quarter gains a second usable floor and a
    # high projecting inhabited tower instead of a low brown house.
    v.box(-70,37,56,-64,37,66,CUT);v.box(-70,38,56,-64,41,66,AIR)
    supported_stair(v,-69,65,-69,58,30,37,1,CUT)
    v.box(-69,37,57,-67,37,58,CUT);v.box(-69,38,57,-67,40,58,AIR)
    v.box(-67,38,63,-65,38,65,WOOD);v.set(-66,39,64,BOOK)
    v.goal('West harbor upper merchant residence registry',-66,38,60)
    for cx,z in ((-70,55),(-64,67)):
        v.octagon(cx,z,43,43,4,CUT);v.octagon(cx,z,44,57,4,IVORY,2)
        for y in (48,54):v.octagon(cx,z,y,y,5,TEAL,3)
        for y in range(58,66):
            rr=max(1,5-(y-58)//2);v.octagon(cx,z,y,y,rr,TEAL if cx<-67 else COPPER)
        finial(v,cx,z,66,GOLD)
    # Save the exact native pre-existing consul staircase envelope before
    # changing the adjoining cathedral wall.
    ra=v.radius; consul=v.a[30-v.low:64-v.low,ra-73:ra-57,ra+12:ra+28].copy()
    # The cathedral's former large flat dark side walls become two deep
    # transepts with distinct civic functions, vaulted roofs, arched bays
    # projecting several blocks and actual upper public viewing galleries.
    for side in (-1,1):
        cx=side*31
        x0,x1=sorted((side*24,side*40))
        v.box(x0,29,-71,x1,30,-55,CUT)
        for z in (-69,-57):
            v.line((side*27,22,z),(side*39,29,z),IVORY,2)
        v.box(x0,31,-71,x1,45,-55,DARK)
        v.box(x0+1,31,-70,x1-1,44,-56,AIR)
        # Distinct large pointed rose windows and layered facade depth,
        # grounded in the original cathedral side frontage.
        for z in (-70,-63,-56):
            pillar(v,side*40,z,31,46,COLUMN,TEAL)
            v.box(side*39,36,z-1,side*41,42,z+1,ICE)
            v.box(side*39,35,z-2,side*42,35,z+2,COPPER)
            v.box(side*39,43,z-2,side*42,44,z+2,IVORY)
        for z in range(-72,-53):
            h=46+round((12 if side<0 else 9)*(1-abs(z+52)/9))
            v.box(x0-1,h-2,z,x1+1,h,z,TEAL if side<0 else SLATE)
            v.set(side*41,h+1,z,GOLD if z%3==0 else IVORY)
        for z in (-70,-56):v.line((side*39,30,z),(side*41,46,z),COLUMN,1)
        v.box(min(side*21,side*27),30,-60,max(side*21,side*27),30,-56,CUT)
        v.box(min(side*21,side*27),31,-60,max(side*21,side*27),35,-56,AIR)
        v.box(x0+2,38,-69,x1-2,38,-57,CUT)
        v.box(x0+2,39,-69,x1-2,43,-57,AIR)
        sx=side*36
        supported_stair(v,sx,-57,sx,-65,30,38,3,CUT)
        v.box(sx-1,38,-66,sx+1,38,-65,CUT);v.box(sx-1,39,-66,sx+1,41,-65,AIR)
        v.box(cx-3,39,-68,cx-1,39,-66,WOOD);v.set(cx-2,40,-67,BOOK if side<0 else AMETHYST)
        v.box(cx+3,39,-66,cx+4,42,-64,BOOK)
        v.box(cx-3,31,-67,cx+3,31,-66,WOOD);v.set(cx,32,-67,LANTERN)
        v.goal('West public cathedral music transept' if side<0 else 'East royal relic reception transept',cx,31,-64)
        v.goal('West elevated choir and manuscript gallery' if side<0 else 'East elevated ceremonial witnesses gallery',cx,39,-62)
        supported_stair(v,sx,-57,sx,-65,30,38,3,CUT)
    v.a[30-v.low:64-v.low,ra-73:ra-57,ra+12:ra+28]=consul
