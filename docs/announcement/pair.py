import sys, glob
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
d=Path(sys.argv[1]); out=Path(sys.argv[2]); out.mkdir(exist_ok=True)
F=ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf",26)
for b in sorted(d.glob("*-before.png")):
    key=b.name[:-11]; a=d/f"{key}-after.png"
    if not a.exists(): continue
    ims=[Image.open(b).convert("RGB"),Image.open(a).convert("RGB")]
    h=max(i.height for i in ims); bar=46; gap=16
    W=sum(i.width for i in ims)+gap
    c=Image.new("RGB",(W,h+bar),"white"); dr=ImageDraw.Draw(c)
    x=0
    for i,(im,lab,col) in enumerate(zip(ims,["BEFORE","AFTER"],["#c0392b","#1e8e3e"])):
        dr.rectangle([x,0,x+im.width,bar-6],fill=col); dr.text((x+16,8),lab,font=F,fill="white")
        c.paste(im,(x,bar)); dr.rectangle([x,bar,x+im.width-1,bar+im.height-1],outline="#d0d0d0",width=2)
        x+=im.width+gap
    c.save(out/f"{key}-pair.png"); print(key, c.size)
