from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
W,H=1600,1000; BG=(7,17,34); CARD=(13,31,56); INK=(241,245,249); MUT=(148,163,184)
RED=(255,75,51); TEAL=(34,211,238); GREEN=(52,211,153); GOLD=(251,191,36); PUR=(167,139,250); OR=(251,146,60)
F='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'; B='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def f(s,b=False): return ImageFont.truetype(B if b else F,s)
def txt(d,x,y,s,size=20,b=False,col=INK,anchor='mm'): d.multiline_text((x,y),s,font=f(size,b),fill=col,anchor=anchor,align='center',spacing=6)
def card(d,xy,col): d.rounded_rectangle(xy,radius=24,fill=CARD,outline=col,width=3)
root=Path(__file__).resolve().parent.parent/'docs/assets'; root.mkdir(parents=True,exist_ok=True)
frames=[]
for fr in range(48):
    p=min(1,fr/35); img=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(img)
    txt(d,800,58,'Governance and Security, Measured',38,True)
    txt(d,800,102,'Databricks Free Edition  |  Unity Catalog nikhil_lab.governance  |  Synthetic data',20,False,MUT)
    kpis=[('1,000','Customers',OR),('630','Visible, non-admin',TEAL),('0','Restricted visible',RED),('630','Masked rows',PUR),('3,500','Visible orders',GOLD),('2','Revenue regions',GREEN)]
    for i,(v,l,c) in enumerate(kpis):
        x=35+i*258; card(d,(x,140,x+238,285),c); txt(d,x+119,195,v,34,True,c); txt(d,x+119,245,l,16,False,MUT)
    card(d,(55,325,785,700),TEAL); txt(d,420,365,'Visible Customers by Region',25,True)
    regions=[('East',360,TEAL),('South',270,GREEN),('West',0,GOLD),('Central',0,PUR)]
    for i,(name,val,c) in enumerate(regions):
        y=425+i*62; txt(d,145,y,name,20,True); d.rounded_rectangle((230,y-18,610,y+18),radius=18,fill=(30,41,59))
        w=int(380*(val/360)*p) if val else 0
        if w: d.rounded_rectangle((230,y-18,230+w,y+18),radius=18,fill=c)
        txt(d,625,y,f'{val:,}',17,True,c,anchor='lm')
    txt(d,420,665,'East/South standard only, restricted hidden',20,True,GREEN)
    card(d,(815,325,1545,700),GOLD); txt(d,1180,365,'Recognized Revenue by Region',25,True)
    rev=[('East',738646,'738,646',TEAL),('South',551965,'551,965',GREEN),('West',0,'hidden',GOLD),('Central',0,'hidden',PUR)]
    for i,(name,val,label,c) in enumerate(rev):
        y=425+i*62; txt(d,930,y,name,19,True)
        d.rounded_rectangle((1010,y-15,1330,y+15),radius=15,fill=(30,41,59))
        w=int(320*(val/738646)*p) if val else 0
        if w: d.rounded_rectangle((1010,y-15,1010+w,y+15),radius=15,fill=c)
        txt(d,1345,y,label,17,True,c,anchor='lm')
    txt(d,1180,665,'No West/Central leak in revenue view',20,True,GREEN)
    card(d,(55,730,1545,925),RED); txt(d,800,775,'Policy checks passed',27,True)
    checks=['Admin check\nadmins = false','Email masked\n***@example.com','Analyst view\n630 rows','Orders filter\n3,500 visible','Admin view\nCASE simulation']
    for i,s in enumerate(checks):
        x=215+i*295; d.ellipse((x-16,822,x+16,854),fill=GREEN); txt(d,x,838,'✓',20,True,(7,17,34)); txt(d,x,888,s,16,True)
    frames.append(img)
frames[-1].save(root/'results-visual.png',optimize=True)
frames[0].save(root/'results-visual.gif',save_all=True,append_images=frames[1:],duration=90,loop=0,optimize=True)

print('done')
