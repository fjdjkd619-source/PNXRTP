#!/usr/bin/env python3
"""Material study from actual exported tiles. This is a flat sampling board, not a game screenshot."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import argparse,math
P=argparse.ArgumentParser();P.add_argument('out',type=Path);a=P.parse_args();root=a.out
S=24; W=43; H=26
B=root/'pack/textures/blocks'
def load(n):return Image.open(B/(n+'.png')).convert('RGBA').resize((S,S),Image.Resampling.NEAREST)
names={}
def get(n):
    if n not in names:names[n]=load(n)
    return names[n]
font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';bold='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
im=Image.new('RGB',(W*S+80,160+3*(H*S+100)),(27,35,48));d=ImageDraw.Draw(im)
d.text((40,32),'LUMINARA  /  MATERIAL STUDIES',font=ImageFont.truetype(bold,28),fill=(234,230,215))
d.text((40,76),'Every square is an actual 32px texture, composited into an illustrative elevation.',font=ImageFont.truetype(font,14),fill=(163,193,201))
d.text((40,97),'Not a Minecraft screenshot or structure-acceptance result.',font=ImageFont.truetype(font,14),fill=(163,193,201))
def drawpanel(yoff,palette,title,subtitle):
    d.text((40,yoff),title,font=ImageFont.truetype(bold,21),fill=(228,223,208))
    d.text((40,yoff+29),subtitle,font=ImageFont.truetype(font,13),fill=(169,187,190))
    yoff+=57
    panel=Image.new('RGBA',(W*S,H*S),(43,62,76,255));paint=ImageDraw.Draw(panel)
    for y in range(H*S):paint.line((0,y,W*S,y),fill=(44+int(y*.04),70+int(y*.045),89+int(y*.04),255))
    def tile(x,y,t):
        if 0<=x<W and 0<=y<H and t is not None:panel.alpha_composite(get(t),(x*S,(H-1-y)*S))
    def box(x0,y0,x1,y1,t):
        for yy in range(y0,y1+1):
            for xx in range(x0,x1+1):tile(xx,yy,t)
    base,trim,pillar,medal,roof,accent,window,wood,ground,green,flower=palette
    # Ground and tiered podium.
    box(1,0,41,0,ground);box(2,1,40,1,trim);box(3,2,39,2,roof)
    box(4,3,38,3,medal)
    # central mass; window holes filled with dark colored backing and translucent windows.
    box(6,4,36,15,base);box(6,16,36,16,pillar)
    # Side wings carry alternating pilasters; recessed pointed windows and cornices.
    for left,right in [(6,14),(28,36)]:
        for x in (left,right):
            box(x,4,x,15,pillar);tile(x,16,medal)
        for cx in (left+3,right-3):
            for yy in range(6,13):
                half=1 if yy<10 else (0 if yy<=12 else -1)
                for xx in range(cx-half,cx+half+1):
                    box(xx,yy,xx,yy,'stone_andesite_smooth');tile(xx,yy,window)
            tile(cx,13,medal)
        box(left,14,right,14,roof);box(left,15,right,15,accent)
    # high central hall and layered circular rose window.
    box(14,4,28,21,base)
    for x in (14,16,26,28):
        box(x,4,x,20,pillar);tile(x,20,medal)
    # portal as two nested stepped arch outlines
    for yy in range(4,15):
        for xx in range(17,26):
            rel=abs(xx-21)
            if yy<=10 and rel<=3 or yy==11 and rel<=2 or yy==12 and rel<=1 or yy==13 and rel==0:
                tile(xx,yy,roof)
                if yy<=9 and rel<=2 or yy==10 and rel<=1 or yy==11 and rel==0:tile(xx,yy,wood)
                else:tile(xx,yy,pillar)
    for yy in range(15,20):
        for xx in range(18,25):
            dist=abs(xx-21)+abs(yy-17)
            if dist<=4:
                tile(xx,yy,medal if dist==4 else window)
    tile(21,17,accent)
    box(14,21,28,21,trim);box(15,22,27,22,medal);box(17,23,25,23,roof);box(19,24,23,24,accent);tile(21,25,medal)
    # Flanking minor towers, crenellations and ornamental roof ridges.
    for x in (4,38):
        box(x,4,x+2,18,base)
        box(x,5,x,18,pillar);box(x+2,5,x+2,18,pillar)
        box(x+1,7,x+1,16,window)
        box(x-1,18,x+3,18,medal);box(x,19,x+2,19,roof);tile(x+1,20,accent)
    # Walkway ornament and plant sprites on moss/soil base.
    for x in list(range(7,14))+list(range(29,36)):
        tile(x,3,ground);tile(x,4,green)
        if x%2==0:tile(x,5,flower)
    im.paste(panel,(40,yoff),panel)
    d.rectangle((39,yoff-1,41+W*S,yoff+H*S),outline=(93,145,151))
    return yoff+H*S+24
y=135
y=drawpanel(y,('stonebrick','quartz_block_top','quartz_block_lines','quartz_block_chiseled','deepslate/deepslate_tiles','glazed_terracotta_blue','glass_light_blue','planks_spruce','stone_slab_top','moss_block','flower_blue_orchid'),'01   CELESTIAL COURT','Pearl limestone  /  fluted ivory  /  sapphire tracery  /  gilded blue inlay')
y=drawpanel(y,('deepslate/deepslate_bricks','deepslate/polished_deepslate','polished_basalt_side','deepslate/chiseled_deepslate','polished_blackstone_bricks','glazed_terracotta_cyan','glass_cyan','planks_big_oak','cobblestone','moss_block','flower_allium'),'02   EMERALD NIGHT KEEP','Moon-slate masonry  /  carved dark stone  /  jade glass  /  shadowed timber')
y=drawpanel(y,('sandstone_smooth','sandstone_top','stripped_oak_log','sandstone_carved','planks_spruce','glazed_terracotta_white','glass_purple','planks_oak','sandstone_top','moss_block','flower_tulip_pink'),'03   HEARTH GARDEN','Sunlit sandstone  /  honey oak  /  rose-jade ceramic  /  lavender glass')
im.crop((0,0,im.width,y+22)).save(root/'Luminara-material-studies.png',compress_level=8)
