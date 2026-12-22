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
    kpis=[('1,000','Customers',OR),('500','Visible after filter',TEAL),('0','West + Central visible',RED),('500','Masked rows',PUR),('450 / 50','Standard / restricted',GOLD),('4','Region revenue rows',GREEN)]
    for i,(v,l,c) in enumerate(kpis):
        x=35+i*258; card(d,(x,140,x+238,285),c); txt(d,x+119,195,v,34,True,c); txt(d,x+119,245,l,16,False,MUT)
    card(d,(55,325,785,700),TEAL); txt(d,420,365,'Visible Customers by Region',25,True)
    regions=[('East',250,TEAL),('South',250,GREEN),('West',0,GOLD),('Central',0,PUR)]
    for i,(name,val,c) in enumerate(regions):
        y=425+i*62; txt(d,145,y,name,20,True); d.rounded_rectangle((230,y-18,610,y+18),radius=18,fill=(30,41,59))
        w=int(380*(val/250)*p) if val else 0
        if w: d.rounded_rectangle((230,y-18,230+w,y+18),radius=18,fill=c)
        txt(d,625,y,f'{val:,}',17,True,c,anchor='lm')
    txt(d,420,665,'Row filter allows East and South only',20,True,GREEN)
    card(d,(815,325,1545,700),GOLD); txt(d,1180,365,'Recognized Revenue by Region',25,True)
    for i,name in enumerate(['East','South','West','Central']):
        y=425+i*62; c=[TEAL,GREEN,GOLD,PUR][i]; txt(d,930,y,name,19,True)
        d.rounded_rectangle((1010,y-15,1330,y+15),radius=15,fill=(30,41,59))
        w=int(320*p); d.rounded_rectangle((1010,y-15,1010+w,y+15),radius=15,fill=c)
        txt(d,1345,y,'392,500',17,True,c,anchor='lm')
    txt(d,1180,665,'Total recognized revenue 1,570,000.00',20,True,GREEN)
    card(d,(55,730,1545,925),RED); txt(d,800,775,'Policy checks passed',27,True)
    checks=['Email masked\n***@example.com','Phone masked\n***-***-01','Analyst view\n500 rows','Tags pii, domain\nretention','Group grants\ndocumented only']
    for i,s in enumerate(checks):
        x=215+i*295; d.ellipse((x-16,822,x+16,854),fill=GREEN); txt(d,x,838,'✓',20,True,(7,17,34)); txt(d,x,888,s,16,True)
    frames.append(img)
frames[-1].save(root/'results-visual.png',optimize=True)
frames[0].save(root/'results-visual.gif',save_all=True,append_images=frames[1:],duration=90,loop=0,optimize=True)

# Architecture, light platform style, text inside boxes
img=Image.new('RGB',(1600,900),(248,250,252)); d=ImageDraw.Draw(img)
NAVY=(15,23,42); GREY=(100,116,139)
txt(d,800,55,'Unity Catalog Governance Architecture',34,True,NAVY)
txt(d,800,95,'Row filter, column masks, tags, analyst views. Synthetic data, Dec 21, 2026',19,False,GREY)
def box(x,y,w,h,title,lines,col):
    d.rounded_rectangle((x,y,x+w,y+h),radius=20,fill=(255,255,255),outline=col,width=3)
    txt(d,x+w/2,y+38,title,21,True,NAVY)
    for i,l in enumerate(lines): txt(d,x+w/2,y+82+i*30,l,17,False,GREY)
box(60,180,330,300,'Synthetic sources',['customers 1,000','orders 5,000','4 regions','PII email, phone'],OR)
box(470,180,660,300,'nikhil_lab.governance',['row filter region_filter','East + South visible 500','mask_email, mask_phone','tags pii, domain, retention'],RED)
box(1210,180,330,300,'Analyst views',['vw_customer_analyst 500','vw_region_revenue 4','masked PII only','no base table grant'],TEAL)
for x in (390,1130):
    d.line((x,330,x+80,330),fill=NAVY,width=4); d.polygon([(x+80,330),(x+62,320),(x+62,340)],fill=NAVY)
box(60,560,1480,220,'Governance bottom line',['Grants documented for analyst groups, not applied in single user Free Edition','Proof: West and Central visible 0, masked rows 500, revenue 1,570,000.00'],GREEN)
img.save(root/'architecture.png',optimize=True)
img.save(root/'architecture.gif',save_all=True,append_images=[img],duration=1000,loop=0,optimize=True)
print('done')
