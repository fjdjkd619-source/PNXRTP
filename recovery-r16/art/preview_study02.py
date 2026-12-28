"""Actual voxel preview: exteriors and cutaways of the five study02 constructions."""
import argparse,copy,json
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from architecture import DESIGNS
from preview import render,route_audit,PALETTE
PALETTE.update({'iron_bars':(157,162,165),'yellow_wool':(217,180,69),'orange_wool':(200,111,51),'cobweb':(220,225,230)})
IDS={'fantasy_cliffside_library':'WINDSCRIPT / CLIFF ARCHIVE','fantasy_aspen_moot_hall':'AMBERLEAF / COUNCIL HALL','fantasy_aqueduct':'SILVER RUN / AQUEDUCT','fantasy_sky_burial':'WHITEWIND / NECROPOLIS','fantasy_silk_prison':'SILKEN BASTILLE / TWO-LEVEL PRISON'}
def cut(v,y):
    # This is a viewing cut only, never the serialized design.
    w=copy.deepcopy(v);w.a[y-w.low+1:]=0;return w
def main():
    p=argparse.ArgumentParser();p.add_argument('out',type=Path);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=False)
    images=[];routes={}
    for id,label in IDS.items():
        v=DESIGNS[id]();routes[id]=route_audit(v)
        if id=='fantasy_silk_prison':
            im=render(cut(v,-14),a.out/(id+'-lower-cutaway.png'));images.append((label+' / LOWER CUTAWAY',im))
            render(cut(v,-5),a.out/(id+'-upper-cutaway.png'))
        else:
            im=render(v,a.out/(id+'.png'));images.append((label,im))
        if id=='fantasy_sky_burial':render(cut(v,-8),a.out/(id+'-crypt-cutaway.png'))
    (a.out/'routes.json').write_text(json.dumps(routes,indent=2)+'\n')
    W,H=1500,1480;sheet=Image.new('RGB',(W,H),(18,28,40));d=ImageDraw.Draw(sheet);font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',29);small=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',15)
    d.text((35,28),'FANTASY R16  /  ARCHITECTURE STUDY 02',font=font,fill=(227,238,237));d.text((36,72),'Actual block geometry • palette approximation • prison shown as a cutaway',font=small,fill=(142,178,188))
    for i,(label,im) in enumerate(images):
        row=i//3;col=i%3;cell=500 if row==0 else 750;im.thumbnail((cell-36,590),Image.Resampling.LANCZOS);x=col*cell+(cell-im.width)//2;y=110+row*680+(570-im.height)//2;sheet.paste(im,(x,y));d.text((col*cell+20,690+row*680),label,font=small,fill=(232,235,227));d.text((col*cell+20,716+row*680),'Authored voxel sample — not a game screenshot',font=small,fill=(142,178,188))
    sheet.save(a.out/'contact.png')
if __name__=='__main__':main()
