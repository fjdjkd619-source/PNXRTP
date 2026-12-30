from architecture import *
ROOT='fantasy_sleeping_stone_warden'
CHESTS={(-34,1,25):('Warden Pilgrim Offering',[(0,'emerald',2)]),(34,1,25):('Warden Mason Chest',[(0,'iron_ingot',4)]),(0,14,0):('Warden Heart Chamber',[(0,'amethyst_shard',4)]),(0,-7,-4):('Ancient Warden Crypt',[(0,'gold_ingot',2)])}
SPAWNERS={(8,-7,4):'minecraft:zombie'}
def sleeping_stone_warden():
    v=Voxels(radius=65,low=-13,high=69)
    rock='tuff';stone=ANDESITE;trim='polished_diorite';clay='terracotta'
    # irregular stepped terrace beneath kneeling stone giant
    for y,r in ((-10,32),(-7,35),(-4,39)):
        v.octagon(0,0,y,y+2,r,rock)
    v.octagon(0,0,-1,0,42,MOSS)
    for x in (-19,19):
        # bent knee, articulated foreleg, split toe blocks
        v.box(x-10,1,5,x+10,9,24,stone)
        v.octagon(x,7,10,17,11,rock)
        v.box(x-8,1,24,x+8,4,30,stone)
        for dx in (-6,0,6):
            v.box(x+dx-2,1,30,x+dx+2,3,33,trim)
        v.box(x-8,5,21,x+8,6,24,trim)
        for z in range(10,25,4):v.box(x-10,3,z,x-9,7,z,SLATE);v.box(x+9,3,z,x+10,7,z,SLATE)
    # central body, sculptured plate armor rather than flat tower
    for y in range(9,39):
        r=round(13+3*math.sin(math.pi*(y-9)/30))
        v.octagon(0,-7,y,y,r,stone)
        if y%6==0:v.octagon(0,-7,y,y,r+1,SLATE,r-2)
        v.box(-7,y,-14,7,y,0,AIR)
        if 14<=y<=20:
            v.box(-2,y,1,2,y,9,AIR)
        if 22<=y<=30:
            for x in (-8,8):v.box(x-2,y,6,x+2,y,8,trim)
    # suspended right and left arms lean into knees, massive hand fingers
    for side in (-1,1):
        for t in range(18):
            x=side*(15+round(t*.65));y=34-t;z=-7+round(t*1.1);r=5+int(t<5)
            v.octagon(x,z,y,y,r,rock)
            if t%5==0:v.octagon(x,z,y,y,r+1,SLATE,r-1)
        v.box(side*26-6,13,10,side*26+6,17,20,stone)
        for dx in (-4,-1,2,5):v.box(side*26+dx-1,12,20,side*26+dx+1,15,24,trim)
        # armored shoulder cap, stone runes
        v.octagon(side*15,-7,35,38,8,trim)
        for z in range(-13,0,3):v.column(side*22,z,32,36,SLATE)
    # distinct sculptured head bowed forward, nested helmet and embossed crown
    for y in range(39,53):
        r=round(10*math.sqrt(max(.25,1-((y-45)/9)**2)))
        v.octagon(0,-4,y,y,r,rock)
    v.box(-8,43,3,8,49,6,stone)
    v.box(-7,46,6,-3,47,7,AMETHYST);v.box(3,46,6,7,47,7,AMETHYST)
    v.box(-2,42,6,2,46,8,trim)
    v.box(-5,40,4,5,41,7,SLATE)
    v.box(-9,49,2,9,50,5,trim)
    for x in (-7,-3,3,7):
        v.column(x,-4,52,56,SLATE);v.set(x,57,-4,GOLD)
    v.box(-8,51,-8,8,52,1,SLATE)
    # heart chamber at torso, broad front steps supported by stone wedges
    v.box(-9,13,-13,9,13,5,trim)
    v.box(-8,14,-12,8,20,5,AIR)
    v.box(-3,14,4,3,19,10,AIR)
    stair(v,0,31,0,5,0,13,width=5,m=stone)
    for z in range(5,32):
        y=round((31-z)*13/26)
        v.box(-2,0,z,2,y,z,stone);v.box(-2,y+1,z,2,y+3,z,AIR)
    for x in (-6,6):
        pillar(v,x,-9,14,20,trim,SLATE);v.set(x,21,-9,LIGHT)
    for x in (-4,4):v.box(x-1,14,-4,x+1,15,-3,BOOK)
    # approach courtyard with weathered shrine and wild foliage
    for x in (-34,34):
        for z in (23,29):pillar(v,x+4,z,1,6,trim,SLATE)
        v.box(x-3,6,21,x+5,7,30,rock);v.box(x-2,8,22,x+4,8,29,SLATE)
    for x,z in ((-33,15),(33,15),(-27,-22),(27,-22),(0,-30)):
        v.column(x,z,1,7,LOG);v.disk(x,z,7,9,4,LEAF);v.disk(x,z,10,10,2,LEAF2)
    for x in range(-26,27,4):
        v.box(x,0,-27,x+2,0,-25,GARDEN)
    # below statue: excavated crypt hallway and ritual chamber
    v.box(-18,-8,-12,18,-8,12,STONE);v.box(-17,-7,-11,17,-3,11,AIR)
    stair(v,-32,23,-32,4,0,-8,width=3,m=stone)
    for z in range(4,24):
        y=round((23-z)*-8/19);v.box(-33,y+1,z,-31,3,z,AIR)
    v.box(-32,-8,2,-17,-8,6,trim);v.box(-32,-7,2,-17,-4,6,AIR)
    for x in (-12,12):
        for z in (-8,0,8):pillar(v,x,z,-7,-2,trim,SLATE)
    v.box(-4,-8,-8,4,-8,-2,AMETHYST)
    v.set(8,-7,4,'mob_spawner');v.goal('crypt guardian',8,-7,3)
    # worn plate-armor panels, asymmetric fractured stone sections, creeping vegetation
    for side in (-1,1):
        for y in range(19,34):
            x=side*round(10+2*math.sin((y-19)*math.pi/14))
            v.box(x-2,y,7,x+2,y,8,trim)
            if y%3==0:v.box(x-1,y,9,x+1,y,9,SLATE)
        for z in (11,16,21):
            x=side*19
            v.box(x-7,8,z-1,x+7,9,z+1,SLATE)
            v.box(x-5,10,z,x+5,10,z,trim)
        for y in range(39,51):
            x=side*7;v.box(x,y,5,x,y,6,trim)
        v.box(side*10-1,47,-2,side*10+1,49,1,SLATE)
    # central engraved face surround and chest banner (not obstruction of heart doorway)
    v.box(-5,48,7,5,49,7,trim)
    for x in (-5,-3,3,5):v.set(x,49,8,GOLD)
    v.box(-4,42,7,4,42,8,SLATE)
    # uneven wild hillside and low ancient retaining walls
    for x,z,h in ((-31,-17,4),(30,-20,5),(-34,4,3),(34,3,3),(0,-31,5)):
        for y in range(1,h+1):
            v.octagon(x,z,y,y,max(2,7-y),MOSS if y==h else rock)
        v.column(x,z,h+1,h+4,LOG);v.disk(x,z,h+4,h+5,2,LEAF2)
    for x in (-24,24):
        for z in (-24,-18,-12):
            v.box(x-2,1,z-2,x+2,1,z+2,rock);v.box(x-1,2,z-1,x+1,4,z+1,stone);v.set(x,5,z,LEAF)
    # Secondary carved armour plates, etched brow, finger joints and
    # asymmetric diadem make the fallen giant a distinct fantasy monument.
    for side in (-1,1):
        for y in range(19,34):
            x=side*round(10+2*math.sin((y-19)*math.pi/14))
            v.box(x-1,y,9,x+1,y,10,trim)
            if y%4==0:v.set(x,y,11,GOLD);v.set(x,y,10,GOLD)
        for dx in (-5,-1,3):
            x=side*26+dx
            v.box(x-1,15,20,x+1,15,23,SLATE)
            v.box(x,15,23,x,16,24,trim)
        for z in range(-13,1,4):
            v.box(side*15-3,38,z,side*15+3,39,z+1,SLATE)
        v.box(side*9-1,46,3,side*9+1,49,6,SLATE)
        v.set(side*9,48,7,GOLD);v.set(side*9,48,6,GOLD)
    for x in range(-8,9):
        y=50+round(2*(1-abs(x)/8))
        v.box(x,49,3,x,y,5,trim);v.set(x,y,6,SLATE)
    # Heart shrine furnished in distinct sacred niches, clear aisle stays open.
    for x in (-7,7):
        for z in (-10,-5,1):
            v.box(x-1,14,z-1,x+1,14,z+1,CUT)
            v.column(x,z,15,19,COLUMN)
            v.set(x,18,z+1,LANTERN);v.set(x,18,z,trim)
    arch(v,0,14,-10,5,6,1,trim,SLATE)
    v.box(-2,14,-9,2,14,-7,AMETHYST)
    v.box(-2,15,-9,2,15,-9,GOLD)
    # Existing side pilgrim shrines now have roof finials, deep masonry
    # archways and sheltered devotional alcoves rather than simple slabs.
    for cx in (-34,34):
        for z in (21,30):
            arch(v,cx,1,z,3,5,1,trim,SLATE)
            v.box(cx-2,1,z,cx+2,3,z,AIR)
        v.box(cx-3,8,22,cx+4,8,29,trim)
        v.box(cx-2,9,23,cx+3,9,28,SLATE)
        finial(v,cx,25,10,GOLD)
    # The second crypt room is accessible through a short side passage.
    v.box(17,-8,-8,26,-8,1,STONE);v.box(17,-7,-8,26,-4,1,AIR)
    v.box(26,-7,-8,26,-4,1,SLATE);v.box(17,-7,-8,26,-4,-8,SLATE)
    v.box(17,-7,1,26,-4,1,SLATE);v.box(17,-3,-8,26,-3,1,STONE)
    v.box(16,-7,-5,19,-4,-2,AIR)
    for x in (20,24):
        pillar(v,x,-6,-7,-4,trim,SLATE)
        v.box(x-1,-7,-1,x+1,-6,-1,BOOK);v.set(x,-5,-1,LANTERN)
    v.box(23,-7,-6,25,-7,-4,AMETHYST)
    v.goal('entry',0,1,34);v.goal('hidden crypt archive',22,-7,-3);v.goal('heart chamber',0,14,2);v.goal('crypt passage',-22,-7,4);v.goal('crypt altar',0,-7,-6)
    # An upper shoulder sanctum is actually carved inside the giant, with
    # real stairs from the heart shrine and visible deep relief apertures.
    from architecture_study03 import supported_stair
    v.box(-7,24,-13,7,24,0,trim);v.box(-7,25,-12,7,32,-1,AIR)
    supported_stair(v,-5,2,-5,-11,13,24,3,trim)
    v.box(-6,24,-12,-4,24,-10,trim);v.box(-6,25,-12,-4,27,-10,AIR)
    for x in (-6,6):
        for z in (-11,-5,-2):
            pillar(v,x,z,25,31,trim,SLATE)
            v.box(x-1,25,z-1,x+1,25,z+1,CUT)
            v.set(x,26,z,LANTERN)
        v.box(x,25,-9,x,29,-7,BOOK)
    mosaic(v,0,-6,24,4,SLATE,AMETHYST)
    v.box(-2,25,-10,2,26,-9,AMETHYST);v.set(0,27,-9,LIGHT)
    v.box(-6,13,1,-2,13,4,trim);v.box(-6,14,1,-2,16,4,AIR)
    supported_stair(v,-5,2,-5,-11,13,24,3,trim)
    v.box(-6,24,-12,-2,24,-11,trim);v.box(-6,25,-12,-2,27,-11,AIR)
    v.box(-6,13,2,0,13,4,trim);v.box(-6,14,2,0,16,4,AIR)
    supported_stair(v,-5,2,-5,-11,13,24,3,trim)
    v.goal('upper shoulder reliquary',0,25,-4)
    # Open, furnished left knee chapel and right mason's restoration chamber:
    # small genuine rooms cut rather than additional towers that hide the sculpture.
    for side in (-1,1):
        cx=side*19
        v.box(cx-7,1,8,cx+7,6,23,AIR)
        v.box(cx-6,0,9,cx+6,0,22,trim)
        v.box(cx-3,1,22,cx+3,4,27,AIR)
        v.box(cx-3,0,23,cx+3,0,30,trim)
        for z in (10,16,21):
            for x in (cx-6,cx+6):
                pillar(v,x,z,1,6,trim,SLATE)
            v.box(cx-4,1,z,cx-2,1,z+1,WOOD);v.set(cx-3,2,z,LANTERN)
            v.box(cx+3,1,z,cx+4,3,z+1,BOOK if side<0 else WOOD)
        v.box(cx-2,1,10,cx+2,2,11,AMETHYST if side<0 else CUT)
        v.box(min(side*5,cx),0,26,max(side*5,cx),0,28,trim)
        v.box(min(side*5,cx),1,26,max(side*5,cx),3,28,AIR)
        v.box(cx-2,0,21,cx+2,0,28,trim);v.box(cx-2,1,21,cx+2,4,28,AIR)
        v.goal('left knee pilgrims sanctuary' if side<0 else 'right knee restoration workshop',cx,1,19)
    # Mulitple deep armor edges, root vegetation and an engraved back plate.
    for x in range(-10,11,5):
        for y in (21,28,35):
            z=-20
            v.box(x-2,y,z-1,x+2,y+2,z,SLATE)
            v.box(x-1,y+1,z-2,x+1,y+1,z-1,trim)
            v.set(x,y+2,z-2,AMETHYST)
            v.box(x-1,y-1,z-1,x+1,y,z+2,trim)
    for side in (-1,1):
        x=side*19
        for z in (12,19,25):
            for y in (4,8):
                v.box(x+side*10,y,z-2,x+side*11,y+1,z+2,SLATE)
                v.box(x+side*11,y+2,z-1,x+side*11,y+2,z+1,trim)
                v.set(x+side*11,y+3,z,GOLD)
    for (x,y,z),(name,_) in CHESTS.items():
        v.set(x,y-1,z,trim);v.set(x,y,z,'chest');v.goal(name,x,y,z-1)
    return v
