import numpy as np, subprocess, sys, os, glob
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
D='/tmp/claude-0/-home-claude/4e2a7adb-d9d1-55f9-8098-6e0e73499dc0/scratchpad/ucam/'
A='/mnt/user-data/attachments/4e2a7adb-d9d1-55f9-8098-6e0e73499dc0/'
FP='/usr/share/fonts/truetype/google-fonts/Poppins-%s.ttf'
def f(px,w='Medium'): return ImageFont.truetype(FP%w,px)
RED=(210,18,43); CREAM=(236,232,226); INK=(31,31,31); W=(255,255,255); GREY=(70,68,64)
Wd,Hd,FPS=1080,1920,30
logo=Image.open(A+'ec1b456c-100dental-logo.png').convert('RGBA')
def fitw(im,w): return im.resize((w,int(im.height*w/im.width)),Image.LANCZOS)
def ease(x): x=min(max(x,0),1); return 1-(1-x)**3
def eio(x): x=min(max(x,0),1); return x*x*(3-2*x)
def grade(im):
    im=ImageEnhance.Contrast(im).enhance(1.06); im=ImageEnhance.Color(im).enhance(1.08)
    a=np.asarray(im).astype(np.float32); a[...,0]*=1.02; a[...,2]*=0.985
    return Image.fromarray(np.clip(a,0,255).astype(np.uint8))
def frame916(path,cx=0.5,cy=0.5):
    im=Image.open(path).convert('RGB'); tw=int(im.height*9/16)
    if tw<=im.width:
        x0=int((im.width-tw)*cx); im=im.crop((x0,0,x0+tw,im.height))
    else:
        th=int(im.width*16/9); y0=int((im.height-th)*cy); im=im.crop((0,y0,im.width,y0+th))
    return grade(im.resize((Wd*2,Hd*2),Image.LANCZOS))
def kb(base2,t,dur,z0,z1,ax=0.5,ay=0.5):
    z=z0+(z1-z0)*eio(t/dur); a=1/z; cx,cy=Wd*2*ax,Hd*2*ay
    im=base2.transform((Wd*2,Hd*2),Image.AFFINE,(a,0,cx-cx*a,0,a,cy-cy*a),resample=Image.BICUBIC)
    return im.resize((Wd,Hd),Image.LANCZOS).convert('RGBA')
def fade(t,dur,a_in=0.4,lead=0.25,out=0.3):
    k=ease((t-lead)/a_in)
    if t>dur-out: k*=max(0,(dur-t)/out)
    return k
def shadowed(L,fn):
    sh=Image.new('RGBA',(Wd,Hd),(0,0,0,0)); fn(ImageDraw.Draw(sh),(0,0,0),0.75); sh=sh.filter(ImageFilter.GaussianBlur(14)); L.alpha_composite(sh); fn(ImageDraw.Draw(L),W,1.0)
def botcap(c,t,dur,title,sub=None,y=1740):
    k=fade(t,dur)
    if k<=0: return
    dy=int(12*(1-ease((t-0.25)/0.4)))
    def fn(d,col,m):
        al=int(255*k*m); d.text((70,y+dy),title,font=f(54,'Bold'),fill=col+(al,),anchor='ls')
        if sub: d.text((72,y+52+dy),sub,font=f(30,'Regular'),fill=col+(al,),anchor='ls')
    L=Image.new('RGBA',(Wd,Hd),(0,0,0,0)); shadowed(L,fn); ImageDraw.Draw(L).rectangle([72,y-68+dy,116,y-64+dy],fill=RED+(int(255*k),)); c.alpha_composite(L)
def logo_chip(c,k,y=150):
    l=fitw(logo,230); h=l.height+28; w=l.width+56
    L=Image.new('RGBA',(Wd,Hd),(0,0,0,0)); d=ImageDraw.Draw(L); d.rounded_rectangle([70,y,70+w,y+h],radius=h//2,fill=W+(int(240*k),))
    l2=l.copy(); l2.putalpha(l2.split()[-1].point(lambda v:int(v*k))); L.alpha_composite(l2,(98,y+14)); c.alpha_composite(L)
def cover_title(c,t,dur):
    k=fade(t,dur,0.5,0.15,0.3)
    if k<=0: return
    logo_chip(c,k)
    dy=int(14*(1-ease((t-0.15)/0.5)))
    L=Image.new('RGBA',(Wd,Hd),(0,0,0,0)); d=ImageDraw.Draw(L); al=int(255*k)
    d.rectangle([72,300+dy,116,304+dy],fill=RED+(al,))
    d.text((72,356+dy),'MURCIA · UCAM',font=f(24,'Medium'),fill=RED+(al,),anchor='ls')
    d.text((66,430+dy),'Estuvimos en el',font=f(56,'Medium'),fill=INK+(al,),anchor='ls')
    d.text((64,515+dy),'PgO UCAM Day',font=f(80,'Bold'),fill=INK+(al,),anchor='ls')
    c.alpha_composite(L)
def closing(t,dur):
    c=Image.new('RGBA',(Wd,Hd),CREAM+(255,))
    def a(dl): return ease((t-dl)/0.6)
    L=Image.new('RGBA',(Wd,Hd),(0,0,0,0)); dd=ImageDraw.Draw(L)
    l=fitw(logo,420); k=a(0); l2=l.copy(); l2.putalpha(l2.split()[-1].point(lambda v:int(v*k))); L.alpha_composite(l2,((Wd-l.width)//2,700))
    k=a(0.4); dd.rectangle([518,960,562,964],fill=RED+(int(255*k),))
    dd.text((540,1040),'Gracias a todos los que',font=f(46,'Bold'),fill=INK+(int(255*k),),anchor='ms')
    dd.text((540,1100),'pasasteis por el stand',font=f(46,'Bold'),fill=INK+(int(255*k),),anchor='ms')
    k=a(0.9); dd.text((540,1200),'Síguenos para no perderte más',font=f(38,'Bold'),fill=RED+(int(255*k),),anchor='ms')
    c.alpha_composite(L); return c
FOL=[p for p in (D+'folleto_a.png',D+'folleto_b.png') if os.path.exists(p)]
def folleto_card(t,dur):
    c=Image.new('RGBA',(Wd,Hd),CREAM+(255,)); z=1.0+0.03*eio(t/dur)
    ims=[Image.open(p).convert('RGB') for p in FOL]
    if len(ims)==2:
        sh=Image.new('RGBA',(Wd,Hd),(0,0,0,0)); dsh=ImageDraw.Draw(sh)
        for i,(im,x,y,ang) in enumerate(((ims[0],30,500,-3),(ims[1],420,620,4))):
            w=int(620*z); p=im.resize((w,int(im.height*w/im.width)),Image.LANCZOS).convert('RGBA'); p=p.rotate(ang,resample=Image.BICUBIC,expand=True)
            s2=Image.new('RGBA',p.size,(0,0,0,0)); s2.putalpha(p.split()[-1].point(lambda v:int(v*0.35))); s2=s2.filter(ImageFilter.GaussianBlur(14))
            c.alpha_composite(s2,(x+8,y+16)); c.alpha_composite(p,(x,y))
    k=fade(t,dur,0.5,0.3,0.0); d=ImageDraw.Draw(c); al=int(255*k)
    d.rectangle([72,250,116,254],fill=RED+(al,)); d.text((70,318),'Nuestro folleto',font=f(54,'Bold'),fill=INK+(al,),anchor='ls')
    d.text((72,370),'Lo repartimos en el stand',font=f(30,'Regular'),fill=GREY+(al,),anchor='ls')
    return c

P={n:frame916(D+n+'_sr.png',cx,cy) for n,cx,cy in (('fe0dd9c2',0.5,0.5),('7669f4f7',0.35,0.5),('c539f2ec',0.2,0.5))}
P['cat']=grade(Image.open(D+'fe0dd9c2_sr.png').convert('RGB').crop((450,1600,1350,3200)).resize((Wd*2,Hd*2),Image.LANCZOS))
SCAN=sorted(glob.glob(D+'scanf/*.png'))[20:80]
SEG=[('p','fe0dd9c2',3.2,1.0,1.05,0.55,0.45,'cover'),
     ('p','c539f2ec',2.8,1.0,1.05,0.5,0.6,('Nuestro stand',)),
     ('s',None,len(SCAN)/FPS,1,1,0.5,0.5,('Demostraciones en directo',)),
     ('p','cat',2.8,1.04,1.0,0.5,0.6,('Catálogos y novedades',))]
if len(FOL)==2: SEG.append(('f',None,3.2,1,1,0.5,0.5,None))
END=3.2; XF=12
mode=sys.argv[1] if len(sys.argv)>1 else 'render'
out=D+'raw_ucam.mp4'
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-crf','15','-preset','medium','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
n=0; last=None
for k_,(typ,src,dur,z0,z1,ax,ay,txt) in enumerate(SEG):
    N=int(round(dur*FPS))
    for i in range(N):
        t=i/FPS
        if typ=='p': im=kb(P[src],t,dur,z0,z1,ax,ay)
        elif typ=='s': im=grade(Image.open(SCAN[i]).convert('RGB')).convert('RGBA')
        else: im=folleto_card(t,dur)
        if txt=='cover': cover_title(im,t,dur)
        elif txt: botcap(im,t,dur,*txt)
        im=im.convert('RGB'); p.stdin.write(im.tobytes()); n+=1; last=im
        if mode=='stills' and i==int(N*0.6): im.save(D+'stU_%d.png'%k_)
NE=int(END*FPS)
for i in range(NE):
    im=closing(i/FPS,END).convert('RGB')
    if i<XF: im=Image.blend(last,im,eio((i+1)/(XF+1)))
    p.stdin.write(im.tobytes()); n+=1
    if mode=='stills' and i==NE-5: im.save(D+'stU_9.png')
p.stdin.close(); p.wait(); print('frames',n,n/FPS)
