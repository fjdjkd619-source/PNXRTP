#!/usr/bin/env python3
"""Original deterministic pixel art for PNXRTP. Reads no original texture pixels.

The only external inputs are Mojang's official terrain/flipbook path references,
separately hash-pinned; they are used for static path checks, not packaged.
"""
from pathlib import Path
import argparse, hashlib, json, math, random, re, zipfile
from PIL import Image, ImageDraw, ImageFont
import numpy as np

N=32
HEAD='6f63d864-455e-4ab8-9d6f-4eb386f58fce'
MODULE='09d0b155-6d3e-4e56-a14f-8fd20d6e0e22'
REFERENCE_COMMIT='8f675ac1018d3c170a8cc1027421275c7867ad2b'
REFERENCE_SHA={
 'terrain_reference.json':'86adf5ff88e83b863e682924f62e8fbccc2d6c7cf0503f9648cd729af1376086',
 'blocks_reference.json':'13151aec020c98a2b4419fbf13866725e56c7da2b9bca5d033558ed03182722a',
 'flipbook_reference.json':'bc6e227e696002bcc39ce40bde6c4133a3687d08f732b89b054cd047c4fb54d2',
}
ROOT=Path(__file__).resolve().parent
def sha(data): return hashlib.sha256(data).hexdigest()
def palette(c): return tuple(int(c[i:i+2],16) for i in (0,2,4)) if isinstance(c,str) else tuple(c)
def mix(a,b,t): return tuple(round(x*(1-t)+y*t) for x,y in zip(palette(a),palette(b)))
def offset(c,v): return tuple(max(0,min(255,int(i+v))) for i in palette(c))
def rng(key): return random.Random(int(sha(key.encode())[:16],16))
def field(key,base,amp=5,w=N,h=N):
    r=rng(key); base=palette(base)
    a=np.empty((h,w,3),dtype=np.uint8)
    # Broad staggered, periodic low-noise luminance; never speckle every pixel strongly.
    p=(r.random()*6.28, r.random()*6.28)
    for y in range(h):
        for x in range(w):
            q=math.sin(2*math.pi*x/w+p[0])*math.cos(2*math.pi*y/h+p[1])
            n=round(q*amp/2 + r.randrange(-amp,amp+1)/2)
            a[y,x]=offset(base,n)
    return Image.fromarray(a)
def drect(d,b,c): d.rectangle(tuple(b),fill=palette(c))
def poly(d,pts,c): d.polygon(pts,fill=palette(c))
def line(d,pts,c,width=1): d.line(pts,fill=palette(c),width=width)
def tile(key, base, hi, dark, w=16,h=8, style='ashlar', variation=7, moss=False):
    """Staggered hand-cut ashlar with individual stone faces and chipped bevels."""
    r=rng(key); im=Image.new('RGB',(N,N),palette(dark)); d=ImageDraw.Draw(im)
    for row,y0 in enumerate(range(0,N,h)):
        start=-w//2 if row%2 else 0
        for x0 in range(start,N-w//2 if row%2 else N,w):
            c=offset(base,r.randint(-variation,variation))
            # Render each individual face once; the offset seam wraps the same
            # face to the opposite edge rather than drawing unrelated half-stones.
            brick=Image.new('RGB',(w,h),palette(dark));b=ImageDraw.Draw(brick)
            drect(b,(1,1,w-1,h-1),c)
            line(b,[(1,1),(w-2,1)],mix(c,hi,.72))
            line(b,[(1,2),(1,h-2)],mix(c,hi,.4))
            line(b,[(2,h-1),(w-1,h-1)],mix(c,dark,.5))
            line(b,[(w-1,2),(w-1,h-2)],mix(c,dark,.28))
            for _ in range(max(1,w*h//24)):
                x=r.randrange(2,max(3,w-1));y=r.randrange(2,max(3,h-1));b.point((x,y),fill=offset(c,r.choice([-5,-3,3,6])))
            if style=='cut':line(b,[(3,3),(5,3),(6,4)],mix(c,dark,.14))
            if style=='crack':
                x=r.randint(3,w-4);line(b,[(x,1),(x,2),(x+1,3),(x+1,4),(x+3,5)],mix(c,dark,.4))
            if r.random()<.35:b.point((1,1),fill=palette(dark))
            for shift in (-32,0,32):im.paste(brick,(x0+shift,y0))
    if moss:
        # Distinct hand-placed micro tufts with dark bases and pale tips, not noisy green pixels.
        for j in range(10):
            x=r.randrange(32); y=r.choice([0,7,8,15,16,23,24,31])+r.choice([-1,0,1])
            for dx,dy,col in [(-1,0,'53694c'),(0,0,'6d8155'),(1,0,'859767'),(0,-1,'a2ac7a'),(2,1,'4c6650')]:
                im.putpixel(((x+dx)%32,(y+dy)%32),palette(col))
    return im

def fieldstone(key,base,hi,dark,moss=False):
    """Periodic irregular rough cobbles; chipped organic shapes rather than a brick grid."""
    r=rng('luminara-fieldstone-layout'); points=[]
    for cy in range(4):
        for cx in range(4):points.append((cx*8+r.uniform(2,6),cy*8+r.uniform(2,6)))
    owner=np.zeros((32,32),dtype=int)
    for y in range(32):
        for x in range(32):
            def m(p):
                dx=abs(x-p[0]);dy=abs(y-p[1]);return min(dx,32-dx)**2+min(dy,32-dy)**2
            owner[y,x]=min(range(len(points)), key=lambda i:m(points[i]))
    r=rng(key);colors=[offset(base,r.randint(-10,10)) for _ in points]
    im=Image.new('RGB',(32,32));
    for y in range(32):
        for x in range(32):
            p=owner[y,x];col=offset(colors[p],r.randint(-3,3))
            north=owner[(y-1)%32,x]!=p;west=owner[y,(x-1)%32]!=p
            south=owner[(y+1)%32,x]!=p;east=owner[y,(x+1)%32]!=p
            if south or east:col=mix(col,dark,.88)
            elif north or west:col=mix(col,hi,.63)
            elif owner[(y+2)%32,x]!=p or owner[y,(x+2)%32]!=p:col=mix(col,dark,.17)
            if moss and (south or east) and r.random()<.36:col=mix('527458','99a77a',r.random())
            im.putpixel((x,y),col)
    return im

def limestone(key,base,hi,dark,flute=False,top=False):
    im=field(key,base,5);d=ImageDraw.Draw(im);r=rng(key)
    if top:
        drect(d,(0,0,31,31),dark)
        drect(d,(1,1,30,30),hi)
        drect(d,(2,2,29,29),base)
        drect(d,(4,4,27,27),mix(base,dark,.22))
        drect(d,(5,5,26,26),mix(base,hi,.23))
        poly(d,[(16,6),(26,16),(16,26),(6,16)],mix(base,dark,.25))
        poly(d,[(16,8),(24,16),(16,24),(8,16)],hi)
        poly(d,[(16,10),(22,16),(16,22),(10,16)],base)
    elif flute:
        for x in range(0,32,8):
            drect(d,(x,0,x+1,31),mix(base,dark,.55))
            drect(d,(x+2,0,x+3,31),mix(base,hi,.55))
            drect(d,(x+4,0,x+6,31),mix(base,dark,.12))
            line(d,[(x+7,0),(x+7,31)],mix(base,dark,.25))
        # Cap and sill create coherent stacked pilasters. Not to be used on tall pillars themselves.
    else:
        for i in range(5):
            x=r.randrange(28); y=r.randrange(30)
            line(d,[(x,y),(x+2,y+1),(x+3,y+1)],mix(base,hi,.25))
    return im

def carved(key,base,hi,dark,accent,variant='rose'):
    """One block carved traceries: octagonal cornice, recessed gold/teal gemstone or heraldic iris."""
    im=field(key,base,6);d=ImageDraw.Draw(im)
    # Beveled frame, corners cut into triangular keys.
    drect(d,(0,0,31,31),dark)
    drect(d,(1,1,30,30),hi)
    drect(d,(2,2,29,29),base)
    drect(d,(3,3,28,28),mix(base,dark,.25))
    drect(d,(4,4,27,27),base)
    if variant=='column':
        for x in (4,24):
            drect(d,(x,5,x+3,27),mix(base,dark,.45))
            line(d,[(x+1,5),(x+1,27)],hi)
        poly(d,[(16,4),(25,13),(25,24),(22,27),(10,27),(7,24),(7,13)],dark)
        poly(d,[(16,7),(23,14),(23,24),(21,25),(11,25),(9,24),(9,14)],mix(base,hi,.35))
        poly(d,[(16,10),(20,14),(20,22),(16,25),(12,22),(12,14)],accent)
        line(d,[(16,11),(13,14),(13,21),(16,24)],mix(accent,hi,.6))
        drect(d,(15,13,16,21),mix(accent,dark,.2))
    else:
        outer=[(11,5),(20,5),(26,11),(26,20),(20,26),(11,26),(5,20),(5,11)]
        poly(d,outer,dark)
        poly(d,[(12,6),(19,6),(25,12),(25,19),(19,25),(12,25),(6,19),(6,12)],hi)
        poly(d,[(12,8),(19,8),(23,12),(23,19),(19,23),(12,23),(8,19),(8,12)],mix(base,dark,.22))
        # Four petal-like radial insets, plus diamond medallion.
        for pts in [[(16,7),(20,12),(16,15),(12,12)],[(24,16),(19,20),(16,16),(19,12)],[(16,24),(12,19),(16,16),(20,19)],[(7,16),(12,12),(15,16),(12,20)]]:
            poly(d,pts,mix(accent,dark,.12))
        poly(d,[(16,12),(20,16),(16,20),(12,16)],hi)
        poly(d,[(16,14),(18,16),(16,18),(14,16)],accent)
        # Recessed corner nail details and carved bevel glints.
        for x,y in [(5,5),(26,5),(5,26),(26,26)]: drect(d,(x,y,x+1,y+1),mix(base,dark,.65))
        line(d,[(11,5),(20,5)],hi)
        line(d,[(5,11),(5,20)],hi)
    return im

def glazed(key,cream,main,accent,gold,background=None):
    """Original inlaid ceramic with radial flower and repeat-compatible corner quarters."""
    bg=background or cream
    im=field(key,bg,3);d=ImageDraw.Draw(im)
    # Double-thread ornamental frame, quarters resolve to four-point star across tile seams.
    for a in (1,30):
        line(d,[(a,0),(a,31)],main);line(d,[(0,a),(31,a)],main)
    for x,y,sx,sy in [(0,0,1,1),(31,0,-1,1),(0,31,1,-1),(31,31,-1,-1)]:
        pts=[(x,y),(x+sx*7,y),(x+sx*5,y+sy*3),(x+sx*3,y+sy*5),(x,y+sy*7)]
        poly(d,pts,accent);line(d,[(x+sx,y+sy*4),(x+sx*4,y+sy)],gold)
    # Four pointed outer crests & four inner leaves, all connected to the center.
    for pts in [[(15,3),(20,8),(18,12),(13,12),(11,8)],[(28,15),(23,20),(19,18),(19,13),(23,11)],[(16,28),(11,23),(13,19),(18,19),(20,23)],[(3,16),(8,11),(12,13),(12,18),(8,20)]]:
        poly(d,pts,main)
    poly(d,[(15,7),(24,16),(16,24),(7,16)],accent)
    poly(d,[(16,10),(21,16),(16,21),(10,16)],cream)
    poly(d,[(16,12),(20,16),(16,20),(12,16)],main)
    poly(d,[(16,14),(18,16),(16,18),(14,16)],gold)
    line(d,[(16,7),(12,11)],gold);line(d,[(24,16),(20,12)],gold)
    return im

def plank(key,base,hi,dark,rows=4):
    r=rng(key);im=Image.new('RGB',(32,32),palette(dark));d=ImageDraw.Draw(im)
    for i in range(rows):
        h=32//rows;y=i*h
        col=offset(base,r.randint(-6,6))
        drect(d,(0,y+1,31,y+h-1),col)
        line(d,[(0,y+1),(31,y+1)],mix(col,hi,.6))
        line(d,[(0,y+h-1),(31,y+h-1)],mix(col,dark,.4))
        joint=(i*11+19)%32
        line(d,[(joint,y+2),(joint,y+h-2)],mix(col,dark,.65))
        for _ in range(8):
            x=r.randrange(29);dy=r.randrange(2,max(3,h-1));ln=r.randrange(2,9)
            line(d,[(x,y+dy),(min(31,x+ln),y+dy)],offset(col,r.choice([-6,-5,5,7])))
        if i%2==0:
            x=(i*7+8)%29;yy=y+h//2
            line(d,[(x-3,yy),(x-1,yy-1),(x+3,yy-1),(x+5,yy),(x+2,yy+1),(x,yy+1)],mix(col,dark,.25))
            d.point((x+1,yy),fill=mix(col,dark,.7))
    return im

def bark(key,base,hi,dark,stripped=False,top=False):
    r=rng(key);im=field(key,base,7);d=ImageDraw.Draw(im)
    if top:
        # Square heartwood end grain; continuous growth rings with slightly offset corners.
        for i in (0,2,5,8,11,14):
            c=dark if i==0 else mix(base,dark,.29 if i%2==0 else .19)
            d.rectangle((i,i,31-i,31-i),outline=palette(c))
            if i>=2 and i<14: line(d,[(i+1,i+1),(30-i,i+1),(30-i,30-i)],mix(base,hi,.45))
        poly(d,[(15,13),(18,15),(16,19),(13,16)],mix(base,dark,.3))
        return im
    x=0
    while x<32:
        width=r.choice([4,5,6,7])
        line(d,[(x,0),(x,min(32,r.randrange(9,18))),(min(31,x+1),22),(x,31)],mix(base,dark,.25 if stripped else .72),1)
        if x+1<32: line(d,[(x+1,0),(x+1,14),(min(31,x+2),20),(x+1,31)],mix(base,hi,.45))
        for _ in range(3):
            xx=min(31,x+r.randrange(max(1,width))); y=r.randrange(29)
            line(d,[(xx,y),(xx,min(31,y+r.randrange(2,7)))],mix(base,dark,.16))
        x+=width
    return im

def mineral(key,base,hi,dark,kind='vein'):
    r=rng(key);im=field(key,base,7);d=ImageDraw.Draw(im)
    if kind=='crystal':
        for i in range(9):
            x=r.randrange(31);y=r.randrange(31);h=r.randrange(5,12);w=r.randrange(3,7)
            pts=[(x,y-h),(x+w,y-2),(x+w-1,y+h//2),(x-w+2,y+h//2),(x-w,y-2)]
            poly(d,pts,mix(base,dark,.3));poly(d,[(x,y-h),(x-1,y+2),(x-w+2,y+h//2),(x-w,y-2)],mix(base,hi,.6))
            poly(d,[(x,y-h),(x+w,y-2),(x+w-1,y+h//2),(x,y+2)],mix(base,hi,.2))
            if x+1<32 and y-4>=0: d.point((x+1,y-4),fill=palette(hi))
    elif kind=='ice':
        for i in range(8):
            x=r.randrange(32); y=r.randrange(32)
            pts=[(x,y),(x+3,y+3),(x+7,y+3),(x+11,y+7)]
            line(d,pts,mix(base,hi,.35));line(d,[(p[0],p[1]+1) for p in pts],mix(base,dark,.08))
        for i in range(3):
            x=r.randrange(30);y=r.randrange(30); d.point((x,y),fill=palette(hi))
    else:
        # thin branching veins, not bold graphic stripes.
        for i in range(9):
            x=r.randrange(32);y=r.randrange(32)
            pts=[(x,y),(x+2,y+1),(x+4,y+1),(x+7,y+3)]
            line(d,pts,mix(base,hi,.24));line(d,[(x+4,y+1),(x+6,y-1)],mix(base,dark,.14))
    return im

def glass(key,base,hi,lead,ornate=True):
    """Translucent colored glass with jewel-toned tracery. No opaque center."""
    c=palette(base); im=Image.new('RGBA',(32,32),(*c,28));d=ImageDraw.Draw(im)
    # Frame with thin metal lines - seams meet visibly.
    l=palette(lead);h=palette(hi)
    d.rectangle((0,0,31,31),outline=(*l,240));d.rectangle((1,1,30,30),outline=(*h,185))
    if ornate:
        ring=[(15,4),(25,11),(25,20),(16,27),(6,20),(6,11),(15,4)]
        d.line(ring,fill=(*l,200),width=1)
        d.polygon([(15,6),(23,12),(23,19),(16,24),(8,19),(8,12)],fill=(*c,54))
        d.polygon([(16,11),(21,16),(16,21),(11,16)],outline=(*h,197),fill=(*c,24))
        for a,b in [((0,0),(7,7)),((31,0),(24,7)),((31,31),(24,24)),((0,31),(7,24))]:
            d.line([a,b],fill=(*l,196))
    d.line([(3,8),(8,3)],fill=(*h,107));d.line([(4,14),(14,4)],fill=(*h,62))
    return im

def earth(key,base,hi,dark,kind='dirt'):
    im=field(key,base,5); d=ImageDraw.Draw(im); r=rng(key)
    for i in range(42 if kind!='moss' else 35):
        x=r.randrange(32);y=r.randrange(32)
        if kind=='moss':
            col=mix(base,hi,r.uniform(.22,.62)); shadow=mix(base,dark,.3)
            for dx,dy in [(0,0),(1,0),(0,1),(-1,1)]:im.putpixel(((x+dx)%32,(y+dy)%32),palette(col))
            im.putpixel(((x+1)%32,(y+1)%32),palette(shadow))
            im.putpixel((x%32,(y-1)%32),palette(hi if i%5==0 else col))
        else:
            c=mix(base,hi,r.uniform(.13,.5)) if i%3 else mix(base,dark,.25)
            im.putpixel((x,y),palette(c))
            if kind not in ('sand','snow') and i%3!=0:
                im.putpixel(((x+1)%32,y),palette(c));im.putpixel((x,(y+1)%32),palette(mix(base,dark,.12)))
    return im

def flower(key,petal,bright,shade,center,shape):
    """Original single-block cutout sprite, stepped petals and leaf silhouettes."""
    im=Image.new('RGBA',(32,32),(0,0,0,0)); d=ImageDraw.Draw(im)
    stem='426e4e';leaf='66956c';leaf_hi='a4ba80'
    def p(pts,c): d.polygon(pts,fill=(*palette(c),255))
    def l(pts,c,w=1):d.line(pts,fill=(*palette(c),255),width=w)
    # connected stem, roots terminate at bottom; asymmetrical leaves keep natural shape.
    l([(15,31),(15,22),(16,14),(16,9)],stem,2)
    l([(16,30),(16,23),(17,15)],leaf,1)
    p([(15,25),(10,20),(5,20),(9,25),(14,27)],leaf)
    l([(6,21),(10,22),(14,25)],leaf_hi)
    p([(16,21),(20,16),(26,15),(23,20),(17,24)],leaf)
    l([(17,22),(22,18),(25,16)],leaf_hi)
    if shape=='tulip':
        p([(10,4),(12,8),(15,5),(18,8),(22,4),(23,10),(22,15),(19,18),(13,18),(10,15),(9,10)],shade)
        p([(11,6),(14,10),(16,7),(18,11),(21,6),(22,11),(20,16),(16,17),(12,15)],petal)
        l([(12,9),(13,13),(15,15)],bright,2);l([(19,9),(20,12)],bright)
    elif shape=='cluster':
        # bell-shaped blooms hanging from multiple stems
        for x,y,s in [(10,8,-1),(22,6,1),(16,3,0),(22,13,1),(9,15,-1)]:
            l([(16,y+8),(16,y+4),(x,y+1)],stem)
            p([(x-2,y),(x+2,y),(x+3,y+3),(x+2,y+6),(x-2,y+6),(x-3,y+3)],shade)
            p([(x-1,y+1),(x+1,y+1),(x+2,y+4),(x,y+5),(x-2,y+4)],petal)
            l([(x-1,y+1),(x-2,y+3)],bright)
    elif shape=='orb':
        p([(13,2),(19,2),(23,5),(24,10),(22,15),(18,17),(12,16),(8,13),(8,7)],shade)
        for x,y in [(12,5),(17,4),(20,7),(11,10),(16,9),(21,12),(14,14)]:
            p([(x-2,y),(x,y-2),(x+2,y),(x,y+2)],petal)
            d.point((x,y-1),fill=(*palette(bright),255))
    elif shape=='orchid':
        l([(16,17),(11,10)],stem)
        p([(16,3),(19,3),(22,6),(21,10),(26,11),(24,14),(19,14),(16,18),(13,14),(8,14),(6,11),(11,10),(10,6),(13,3)],shade)
        p([(16,4),(19,5),(20,8),(17,11),(15,9),(12,8),(13,5)],petal)
        p([(9,11),(13,10),(15,13),(12,13)],petal);p([(23,11),(20,10),(18,13),(21,13)],petal)
        p([(16,10),(18,13),(16,16),(14,13)],bright)
        d.point((16,12),fill=(*palette(center),255))
    else:
        # petal silhouette with broad eight rays around warm center.
        pts=[(14,2),(18,2),(20,5),(23,4),(26,7),(25,10),(28,12),(27,16),(23,17),(22,20),(18,20),(16,18),(13,20),(10,19),(9,16),(5,16),(4,12),(8,10),(7,7),(10,4),(13,5)]
        p(pts,shade)
        p([(14,4),(18,4),(19,9),(22,6),(24,8),(21,12),(26,13),(24,15),(19,15),(21,18),(18,18),(16,15),(13,18),(11,16),(13,14),(7,14),(7,12),(12,11),(9,8),(11,6),(14,9)],petal)
        l([(14,5),(14,8),(15,10)],bright);l([(10,8),(12,10)],bright)
        p([(14,9),(18,9),(20,12),(18,15),(14,15),(12,12)],center)
        l([(14,10),(17,10)],bright)
    return im

def get_json(name):
    data=(ROOT/name).read_bytes()
    if name in REFERENCE_SHA and sha(data)!=REFERENCE_SHA[name]: raise SystemExit('reference hash mismatch '+name)
    return json.loads(re.sub(r'^\s*//.*$', '',data.decode('utf-8'),flags=re.M))
def paths(obj):
    if isinstance(obj,str):
        if obj.startswith('textures/'):yield obj
    elif isinstance(obj,list):
        for el in obj:yield from paths(el)
    elif isinstance(obj,dict):
        for el in obj.values():yield from paths(el)

def build():
    art={}; labels={}; groups={}; keys={}
    def add(key,name,group,im,path):
        if path in art: raise ValueError(path)
        art[path]=im;labels[path]=name;groups[path]=group;keys[path]=key
    # Warm-white stone and silver ashlar form the monumental classical silhouette.
    s='textures/blocks/'
    for key,path,name,base,hi,dark,w,h,style,moss in [
      ('stone_bricks','stonebrick','Silver limestone ashlar','c2c2b9','ede6d7','686d76',16,8,'cut',False),
      ('mossy_stone_bricks','stonebrick_mossy','Moss-laced monastery wall','a5aba0','d9d4bf','657269',16,8,'cut',True),
      ('cracked_stone_bricks','stonebrick_cracked','Weathered ruin ashlar','a6a69e','ddd8c9','67676d',16,8,'crack',False),
      ('cobblestone','cobblestone','Rough silver fieldstone','959a9e','c8c8bc','626e75',8,8,'cut',False),
      ('cobblestone_mossy','cobblestone_mossy','Forest fieldstone','8d9688','c5c6af','536558',8,8,'cut',True),
      ('deepslate_bricks','deepslate/deepslate_bricks','Midnight fortress masonry','596572','84949d','303c4d',16,8,'cut',False),
      ('deepslate_tiles','deepslate/deepslate_tiles','Moon-slate roof tiles','47566c','8295ac','2d354b',8,8,'cut',False),
      ('cracked_deepslate_bricks','deepslate/cracked_deepslate_bricks','Weathered moon-slate','535967','8993a2','343947',16,8,'crack',False),
      ('polished_blackstone_bricks','polished_blackstone_bricks','Obsidian citadel brick','49475b','83778f','302c3f',16,8,'cut',False),
      ('prismarine_bricks','prismarine_bricks','Sea-glass palace tile','559eaa','aed8cf','2d626e',8,8,'cut',False),
      ('dark_prismarine','prismarine_dark','Deep emerald glazed tile','315e65','77a69b','1d3f4b',8,8,'cut',False),
      ('mud_bricks','mud_bricks','Warm terracotta adobe','ab7f66','d9b18e','75594b',16,8,'ashlar',False),
      ('brick','brick','Rose kiln brick','b37a72','e2aaa0','795358',16,8,'ashlar',False),
    ]:
        add(key,name,'Architecture',fieldstone(key,base,hi,dark,moss) if 'cobblestone' in key else tile(key,base,hi,dark,w,h,style,moss=moss),s+path)
    for key,path,name,base,hi,dark,flute,top in [
      ('calcite','calcite','Pearl limestone','e5ddcf','fff6e2','babbb9',False,False),
      ('polished_andesite','stone_andesite_smooth','Polished cool silver','aeb7b9','d8dfd9','7a8a97',False,False),
      ('smooth_stone','stone_slab_top','Pale dressed paving stone','c7ccc7','f0ede0','91999c',False,False),
      ('polished_deepslate','deepslate/polished_deepslate','Dressed blue-charcoal','566575','839396','343c4e',False,False),
      ('flattened_quartz_block_side','quartz_block_side','Ivory architectural stone','e9e3da','fff7e7','c3c0bd',False,False),
      ('flattened_quartz_block_top','quartz_block_top','Ivory quartz cap','e9e3da','fff7e7','c3c0bd',False,True),
      ('quartz_pillar_side','quartz_block_lines','Ivory fluted pilaster','e3e1d8','fff9e8','adaeb5',True,False),
      ('quartz_pillar_top','quartz_block_lines_top','Pilaster capital','e2e0d7','fff5e3','a4a7b0',False,True),
      ('white_terracotta','hardened_clay_stained_white','Warm white lime ceramic','e6d4c2','f9e9d8','bda99d',False,False),
      ('cut_sandstone','sandstone_smooth','Sunlit sandstone ashlar','dbc89e','f7e3b1','baa782',False,False),
      ('flattened_sandstone_top','sandstone_top','Sandstone capstone','dec89e','f5dfb0','b79e77',False,True),
      ('basalt_side','basalt_side','Dark volcanic columns','5f5863','8c858c','373340',True,False),
      ('polished_basalt_side','polished_basalt_side','Polished night pilaster','5a5668','9792a0','363747',True,False),
    ]: add(key,name,'Architecture',limestone(key,base,hi,dark,flute,top),s+path)
    for key,path,name,base,hi,dark,acc,var in [
      ('chiseled_stone_bricks','stonebrick_carved','Carved star tracery','bebeb7','f0e5d6','72777b','8e989c','rose'),
      ('chiseled_deepslate','deepslate/chiseled_deepslate','Night stone rune','586779','90a6b1','343e51','477b89','rose'),
      ('chiseled_quartz_block_side','quartz_block_chiseled','Ivory arched relief','e1ddd2','fff6e1','a0a9ab','84abb4','column'),
      ('chiseled_quartz_block_top','quartz_block_chiseled_top','Ivory quatrefoil medallion','dedbd0','fff4e0','a1a7ad','88afb4','rose'),
      ('chiseled_sandstone','sandstone_carved','Sandstone sun cartouche','d4c59f','fae9c2','a29476','bd985d','rose'),
    ]:add(key,name,'Ornament',carved(key,base,hi,dark,acc,var),s+path)
    for key,path,name,cream,main,acc,gold,bg in [
      ('white_glazed_terracotta','glazed_terracotta_white','Pearl rose & jade inlay','f0e7d6','69979a','bc7f95','d1ab70','eee1ce'),
      ('blue_glazed_terracotta','glazed_terracotta_blue','Lapis celestial mosaic','d1e4dc','4c739c','89c3ca','e3c18d','496d91'),
      ('cyan_glazed_terracotta','glazed_terracotta_cyan','Emerald arabesque mosaic','d6e7d7','3b7c82','8ab4a5','d9be86','5c9b9e'),
    ]:add(key,name,'Ornament',glazed(key,cream,main,acc,gold,bg),s+path)
    for key,path,name,b,h,d in [
      ('oak_planks','planks_oak','Honey oak flooring','c2a16e','e6c997','7f604d'),
      ('spruce_planks','planks_spruce','Warm chestnut beams','927452','bd9a70','5b463e'),
      ('dark_oak_planks','planks_big_oak','Dark walnut timber','725749','a98065','463e3d'),
    ]:add(key,name,'Timber',plank(key,b,h,d),s+path)
    for key,path,name,b,h,d,st,top in [
      ('oak_log_side','log_oak','Oak bark','8f7863','b7a08a','5d524d',False,False),
      ('oak_log_top','log_oak_top','Oak growth rings','c0a079','dbc19a','896c56',False,True),
      ('spruce_log_side','log_spruce','Spruce bark','74645a','a38c71','483f3d',False,False),
      ('spruce_log_top','log_spruce_top','Spruce end grain','ac8d61','dbb886','6e5c4a',False,True),
      ('stripped_oak_log_side','stripped_oak_log','Stripped golden oak','bca57b','e4cda0','a48a68',True,False),
      ('stripped_oak_log_top','stripped_oak_log_top','Golden heartwood','c3a97a','ecd0a0','927957',True,True),
      ('stripped_spruce_log_side','stripped_spruce_log','Stripped cedar timber','a68b66','d6b387','85705c',True,False),
      ('stripped_spruce_log_top','stripped_spruce_log_top','Cedar heartwood','a98c65','d5b68b','765e52',True,True),
    ]:add(key,name,'Timber',bark(key,b,h,d,st,top),s+path)
    for key,path,name,b,h,d,kind in [
      ('amethyst_block','amethyst_block','Twilight amethyst crystal','756493','bcacd1','493f6b','crystal'),
      ('blue_ice','blue_ice','Glacial turquoise ice','7daebd','d0e8e3','538797','ice'),
      ('ice_packed','ice_packed','Packed frosted ice','97b4ca','e3e7e5','7797b0','ice'),
    ]:add(key,name,'Magic & glass',mineral(key,b,h,d,kind),s+path)
    for key,path,name,b,h,d,ornate in [
      ('glass','glass','Clear diamond-cut window','b8d5d3','e4f0e3','76969c',False),
      ('blue_stained_glass','glass_blue','Sapphire cathedral glass','517ca7','b6dce9','436486',True),
      ('light_blue_stained_glass','glass_light_blue','Sky-sapphire glass','85c2d5','d8eee8','548b9d',True),
      ('cyan_stained_glass','glass_cyan','Jade cathedral glass','519eaa','c0e0d3','3d717d',True),
      ('purple_stained_glass','glass_purple','Lavender cathedral glass','9d88b9','dfcce8','77628e',True),
    ]:add(key,name,'Magic & glass',glass(key,b,h,d,ornate),s+path)
    for key,path,name,b,h,d,kind in [
      ('flattened_stone','stone','Natural silver rock','898c92','b8b8b4','626b74','dirt'),
      ('dirt','dirt','Soft cocoa garden soil','927662','c39b77','665648','dirt'),
      ('coarse_dirt','coarse_dirt','Copper leaf-litter soil','9b8067','c3a17d','675849','dirt'),
      ('moss_block','moss_block','Fern green forest carpet','718b60','b6c285','4a6850','moss'),
      ('dirt_podzol_top','dirt_podzol_top','Autumnal forest earth','92765a','c8a47b','645447','dirt'),
      ('grass_top','grass_top','Biome-tint neutral grass','ababab','d0d0d0','828282','moss'),
      ('sand','sand','Warm pearl sand','dfcda6','fff0cd','baa783','sand'),
      ('red_sand','red_sand','Rose dune sand','c19377','e6bca2','a47761','sand'),
      ('snow','snow','Soft ivory snow','e2e7ec','fcfbf2','c2cdd8','snow'),
      ('gravel','gravel','Mixed river pebbles','a5a3a0','cec7bf','72767b','dirt'),
    ]:add(key,name,'Landscapes',earth(key,b,h,d,kind),s+path)
    for key,path,name,p,b,sh,c,shape in [
      ('poppy','flower_rose','Rosehip bloom','d47f8d','f5b9b5','9f536c','e1c174','daisy'),
      ('dandelion','flower_dandelion','Golden sunshine bloom','e8c568','fff0bc','be934f','a27b50','daisy'),
      ('blue_orchid','flower_blue_orchid','Sky orchid','83bccf','d6edf0','4a8099','eed79c','orchid'),
      ('allium','flower_allium','Lilac amethyst allium','bc9ed1','f2d3e7','8b74a9','dfc4df','orb'),
      ('white_tulip','flower_tulip_white','Ivory tulip','f2e7d7','fffaed','b8b8b1','dccb85','tulip'),
      ('pink_tulip','flower_tulip_pink','Blush tulip','ddb0bd','fbe0de','a57998','ead09c','tulip'),
      ('oxeye_daisy','flower_oxeye_daisy','Meadow pearl daisy','f0e6d6','fff8ed','b8c5c6','d6b463','daisy'),
      ('lily_of_the_valley','flower_lily_of_the_valley','Ivory woodland bells','f0eadc','fff9ef','b6c6b3','e4d8ac','cluster'),
      ('azure_bluet','flower_houstonia','Azure bell cluster','b7cde0','e8f0ed','8299ba','ddc88f','cluster'),
      ('cornflower','flower_cornflower','Bluebell cornflower','84a7d0','c0d8ed','566f9d','e1c394','daisy'),
    ]:add(key,name,'Flowers',flower(key,p,b,sh,c,shape),s+path)
    return art,labels,groups,keys

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,default=ROOT/'out')
    arg=parser.parse_args(); out=arg.out
    if out.exists():raise SystemExit('output must be new: '+str(out))
    out.mkdir(parents=True)
    art,labels,groups,keys=build()
    terrain=get_json('terrain_reference.json')['texture_data']
    flip=get_json('flipbook_reference.json')
    flips={a['flipbook_texture'] for a in flip if 'flipbook_texture' in a}
    manifest=[]
    for stem,im in art.items():
        key=keys[stem]
        if key not in terrain or stem not in set(paths(terrain[key])):raise ValueError((key,stem,terrain.get(key)))
        if stem in flips:raise ValueError('animated texture overridden '+stem)
        assert im.size==(32,32)
        name=stem+'.png'; where=out/'pack'/name;where.parent.mkdir(parents=True,exist_ok=True)
        im.save(where,compress_level=9)
        alpha=np.array(im.getchannel('A')) if im.mode=='RGBA' else np.full((32,32),255)
        if groups[stem]=='Flowers':assert alpha.min()==0 and alpha.max()==255 and set(np.unique(alpha))=={0,255}
        if 'glass' in stem:assert alpha.max()>=180 and alpha.min()<65
        manifest.append(dict(path=name,terrain_key=key,label=labels[stem],group=groups[stem],mode=im.mode,sha256=sha(where.read_bytes()),raw_pixel_sha256=sha(im.tobytes()),opaque_px=int((alpha==255).sum()),transparent_px=int((alpha==0).sum())))
    # Hand-authored icon: ornate celestial arch over blue water, flowers beneath.
    icon=Image.new('RGB',(128,128),(34,48,66));d=ImageDraw.Draw(icon)
    for y in range(128):
        line(d,[(0,y),(127,y)],mix('293f58','697c85',y/128))
    d.ellipse((18,10,109,91),fill=palette('b2c4cb')); d.ellipse((22,14,105,87),fill=palette('172e49'))
    d.ellipse((43,27,84,68),fill=palette('cde0d8')); d.ellipse((47,31,81,65),fill=palette('376a85'))
    d.polygon([(62,17),(89,91),(39,91)],fill=palette('e9e0ca'))
    d.polygon([(62,29),(78,86),(46,86)],fill=palette('407f9b'))
    for x in (10,24,91,105):
        d.rectangle((x,38,x+10,100),fill=palette('d6d3c4'));d.rectangle((x-2,33,x+12,40),fill=palette('ede5cd')); d.rectangle((x+3,43,x+6,92),fill=palette('879b9c'));d.rectangle((x-3,99,x+13,104),fill=palette('bac8c5'))
    for y in (95,103,112): d.rectangle((0,y,127,y+4),fill=palette('85a9bc'))
    for x in (9,18,102,112):
        d.ellipse((x,108,x+6,114),fill=palette('efbbcf')); d.rectangle((x+3,114,x+4,121),fill=palette('78a378'))
    (out/'pack').mkdir(exist_ok=True);icon.save(out/'pack/pack_icon.png')
    m={'format_version':2,'header':{'name':'R16 | Luminara Atelier','description':'Original 32px palatial stonework, moon-slate, jewel glass, honey wood and meadow flowers. PNXRTP companion overlay.','uuid':HEAD,'version':[1,0,0],'min_engine_version':[1,20,0]},'modules':[{'type':'resources','uuid':MODULE,'version':[1,0,0]}]}
    (out/'pack/manifest.json').write_text(json.dumps(m,indent=2)+'\n')
    arc=out/'PNXRTP-Luminara-Atelier-1.0.0.mcpack'
    with zipfile.ZipFile(arc,'x',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for p in sorted((out/'pack').rglob('*')):
            if not p.is_file():continue
            zi=zipfile.ZipInfo(p.relative_to(out/'pack').as_posix(),(2020,1,1,0,0,0));zi.external_attr=0o100644<<16;zi.compress_type=zipfile.ZIP_DEFLATED
            z.writestr(zi,p.read_bytes())
    # Contact sheet: actual pixels enlarged using nearest neighbour, groups separated.
    fontfile='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';boldfile='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
    font=ImageFont.truetype(fontfile,15);small=ImageFont.truetype(fontfile,12)
    title=ImageFont.truetype(boldfile,31); sub=ImageFont.truetype(boldfile,22)
    cols=6; cw=230;ch=178; margin=38
    buckets={}
    for stem in art:buckets.setdefault(groups[stem],[]).append(stem)
    height=164+sum(52+math.ceil(len(v)/cols)*ch for v in buckets.values())+35
    sheet=Image.new('RGB',(cols*cw+margin*2,height),(27,35,48));d=ImageDraw.Draw(sheet)
    d.text((margin,36),'LUMINARA  /  R16 MATERIAL ATLAS',font=title,fill=(229,226,210))
    d.text((margin,79),'Original 32×32 block textures • actual assets, nearest-neighbour preview • no in-game rendering',font=font,fill=(166,190,197))
    d.line((margin,111,sheet.width-margin,111),fill=(83,132,142),width=2)
    y=137
    for cat,stems in buckets.items():
        d.text((margin,y),cat.upper(),font=sub,fill=(185,219,218));y+=42
        for i,stem in enumerate(stems):
            xx=margin+(i%cols)*cw;yy=y+(i//cols)*ch
            d.rounded_rectangle((xx,yy,xx+cw-12,yy+ch-10),radius=7,fill=(40,50,62),outline=(66,84,97))
            im=art[stem].resize((128,128),Image.Resampling.NEAREST)
            tx=xx+46;ty=yy+10
            if im.mode=='RGBA':
                for cy in range(0,128,16):
                    for cx in range(0,128,16):d.rectangle((tx+cx,ty+cy,tx+cx+15,ty+cy+15),fill=(69,76,83) if (cx//16+cy//16)%2 else (101,111,113))
                sheet.paste(im,(tx,ty),im)
            else:sheet.paste(im,(tx,ty))
            label=labels[stem]
            while d.textlength(label,font=small)>cw-20: label=label[:-1]
            d.text((xx+8,yy+142),label,font=small,fill=(226,221,209))
        y+=math.ceil(len(stems)/cols)*ch+10
    sheet.save(out/'Luminara-contact-sheet.png',compress_level=8)
    # Detail composition built from the actual tiles; explicitly not a world screenshot.
    dmanifest=dict(pack=arc.name,sha256=sha(arc.read_bytes()),bytes=arc.stat().st_size,texture_count=len(art),groups={k:len(v) for k,v in buckets.items()},reference_commit=REFERENCE_COMMIT,reference_sha256={k:sha((ROOT/k).read_bytes()) for k in ('terrain_reference.json','blocks_reference.json','flipbook_reference.json')},client_verified=False,original_pastel_modified=False,assets=manifest)
    (out/'verification.json').write_text(json.dumps(dmanifest,indent=2)+'\n')
    print(json.dumps({k:v for k,v in dmanifest.items() if k!='assets'},indent=2))
if __name__=='__main__':main()
