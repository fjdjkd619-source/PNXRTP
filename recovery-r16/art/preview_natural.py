"""Render actual native natural-structure coordinates; no fabricated terrain."""
import argparse,gzip,json,collections
from pathlib import Path
from architecture import Voxels
from preview import render,PALETTE
from PIL import Image,ImageDraw,ImageFont
PALETTE.update({'grass_block':(113,153,80),'dirt':(129,94,63),'stone':(123,128,134),'andesite':(146,151,154),'gravel':(127,121,116),'clay':(170,178,180),'spruce_log':(93,68,45),'spruce_leaves':(70,111,72),'oak_log':(108,76,45),'oak_leaves':(94,149,66),'fern':(84,150,65),'azure_bluet':(220,230,212),'rooted_dirt':(132,101,63),'moss_block':(106,143,72),'flowering_azalea_leaves':(129,154,90),'azalea_leaves':(83,126,60),'cave_vines':(102,147,66),'hanging_roots':(109,76,43)})
def load(path):
    v=Voxels(radius=124,low=-76,high=90)
    with gzip.open(path,'rt') as f:
        for line in f:
            x,y,z,m=line.rstrip('\n').split('\t');v.set(int(x),int(y),int(z),m.removeprefix('minecraft:'))
    return v
def main():
 p=argparse.ArgumentParser();p.add_argument('native',type=Path);p.add_argument('out',type=Path);a=p.parse_args();a.out.mkdir();images=[];summary={}
 for path in sorted(a.native.glob('*.tsv.gz')):
  v=load(path);id=path.name.removesuffix('.tsv.gz');b=v.bounds();counts=collections.Counter()
  for x,y,z,m in v.entries():counts[m]+=1
  summary[id]={'bounds':b,'dimensions':[b[i+3]-b[i]+1 for i in range(3)],'occupied':sum(counts.values()),'materials':dict(counts)}
  im=render(v,a.out/(id+'.png'));images.append((id,im));print(id,summary[id]['dimensions'],summary[id]['occupied'])
 (a.out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
 W,H=1400,1300;sheet=Image.new('RGB',(W,H),(18,28,40));d=ImageDraw.Draw(sheet);font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',27);small=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16)
 d.text((25,25),'R16 NATURAL STRUCTURES — NATIVE COORDINATE STUDY',font=font,fill=(227,238,237))
 for i,(id,im) in enumerate(images):
  row,col=divmod(i,2);im.thumbnail((660,560),Image.Resampling.LANCZOS);x=col*700+(700-im.width)//2;y=65+row*610+(560-im.height)//2;sheet.paste(im,(x,y));d.text((col*700+24,620+row*610),id,font=small,fill=(230,235,233))
 sheet.save(a.out/'contact.png')
if __name__=='__main__':main()
