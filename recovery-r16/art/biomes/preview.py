#!/usr/bin/env python3
"""Config-derived art-direction cards; swatches for block materials approximate, not game renders."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import json, math
HERE=Path(__file__).resolve().parent
report=json.loads((HERE/'biome-art-01/art-scope-audit.json').read_text());m=json.loads((HERE/'biome-art-01/manifest.json').read_text());rows={r['biome']:r for r in report['profiles']};pal={};[pal.setdefault(r['biome'],r) for r in m['palettes']];
# Approximate colors for material identity, not sampled textures or screenshots.
M={'moss_block':'6f864b','mossy_cobblestone':'6e7961','calcite':'ddd8cd','stone':'8f9597','smooth_sandstone':'e0cfac','tuff':'747a73','diorite':'b8b8b4','amethyst_block':'8e77b7','grass_block':'84a362','coarse_dirt':'8c7255','podzol':'7b5b39','mud':'777067','sand':'ddd2a9','gravel':'98949a','pale_moss_block':'b3c2a8','blackstone':'49464f','basalt':'58565e','deepslate':'4b4d57','obsidian':'30263f','clay':'9facb3','rooted_dirt':'8d7152','mycelium':'988294','mushroom_stem':'d7c6a9','brown_mushroom_block':'a28068','red_mushroom_block':'b65f63','shroomlight':'e8a765','pale_oak_wood':'bcb8ae','black_concrete_powder':'3e4148','packed_mud':'9a8364','sandstone':'d9c49a','terracotta':'b98a73','dirt':'90765a'}
IDS=['ANCIENT_HIGHLANDS','ANCIENT_HIGHLANDS_MEDITERRANEAN','CRYSTAL_HIGHLANDS','CRYSTAL_HIGHLANDS_MEDITERRANEAN','SKYFALL_MEADOW','ENCHANTED_GROVE','ENCHANTED_GROVE_SUBTROPICAL','GOLDEN_ASPEN_SANCTUM','THUNDERROOT_WOODLAND','AZURE_MIST_FEN','MOONLIT_CYPRESS_MARSH','SAPPHIRE_TIDAL_REACH','TIDAL_GROTTO_CLIFFS','BASALT_SMOKER_FIELD','EMBERGLASS_VENTS','GLOAMFATHOM_TRENCH','SUNKEN_KELP_CATHEDRAL','LUMEN_MYCOGLEN','ROOTWOUND_HOLLOW','FANTASY_MOSS_GROTTO','WRAITHBONE_STEPPE']
W,H=1536,1900; img=Image.new('RGB',(W,H),'#131e27');d=ImageDraw.Draw(img);font=lambda size,b=False:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if b else '')+'.ttf',size)
d.text((42,24),'FANTASY R16  /  MATERIAL ATLAS',font=font(37,True),fill='#e8f4f4');d.text((44,77),'21 профилей • значения атмосферы из YAML • веса пород в верхнем слое',font=font(23),fill='#9db9c2');d.text((44,111),'Цветовые образцы пород приблизительны; НЕ скриншот игры и не визуальная приёмка.',font=font(20),fill='#d0bfa5')
for i,bid in enumerate(IDS):
 c=i%3;r=i//3;x=42+c*488;y=154+r*242;cw=464;ch=220;row=rows[bid];rec=pal[bid];d.rounded_rectangle((x,y,x+cw,y+ch),radius=13,fill='#20313b',outline='#405761',width=2)
 title=bid.replace('FANTASY_','').replace('_',' ').title();fs=font(20,True)
 if d.textlength(title,font=fs)>cw-30:fs=font(16,True)
 d.text((x+15,y+12),title,font=fs,fill='#f0f3f5');d.text((x+15,y+47),'FOG        WATER       SKY          GRASS       LEAVES',font=font(13),fill='#abc4ce');
 vals=list(row['atmosphere_after'].values());bw=(cw-30)/5
 for k,v in enumerate(vals):d.rectangle((int(x+15+k*bw),y+68,int(x+15+(k+1)*bw)-2,y+112),fill=v or '#50545a')
 d.text((x+15,y+121),'ВЕРХНИЙ СЛОЙ / относительные веса',font=font(13,True),fill='#a9c5cf');X=x+15;span=cw-30;total=sum(rec['top_material_weights'].values());
 for b,v in rec['top_material_weights'].items():
  width=span*v/total;d.rectangle((round(X),y+144,round(X+width)-1,y+177),fill='#'+M.get(b,'908b78'));X+=width
 labels=' · '.join(b.replace('_',' ') for b in sorted(rec['top_material_weights'],key=rec['top_material_weights'].get,reverse=True)[:3]);f=font(16)
 if d.textlength(labels,font=f)>cw-30:f=font(13)
 d.text((x+15,y+187),labels,font=f,fill='#d8e2dc')
img.save(HERE/'biome-art-01/material-atlas.png')
