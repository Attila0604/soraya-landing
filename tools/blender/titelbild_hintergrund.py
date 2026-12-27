import sys,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
Q,Z=sys.argv[1:3]; F='/home/user/soraya-agent/fonts/'; v=Image.open(Q).convert('RGBA'); W,H=v.size; k=W/2553; rg=np.random.default_rng(11)
def wolke(sx,okt=6):
    a=np.zeros((H,W));g=1;s=0
    for q in range(okt):
        n=max(2,int(sx*2**q)); m=max(2,int(n*H/W)+2); a+=g*np.asarray(Image.fromarray(rg.random((m,n)).astype('f4')).resize((W,H),Image.BICUBIC)); s+=g; g*=.55
    a/=s; return np.clip((a-a.min())/(a.max()-a.min()),0,1)
y,x=np.mgrid[0:H,0:W]; X=(x-W/2)/W; Y=(y-H/2)/W
n1,n2,n3=wolke(3),wolke(4),wolke(9,5)
band=np.exp(-((Y+.30*X-.02)**2)/(2*.11**2)); neb=np.clip(n1*1.5-.55,0,1)*band; gl=np.clip(n2*1.7-.75,0,1)*band
im=np.zeros((H,W,3))+np.array([9,5,26])
im+=neb[...,None]*np.array([96,34,150])*1.05+gl[...,None]*np.array([150,60,120])*.7+(np.clip(n3-.5,0,1)*band)[...,None]*np.array([60,60,170])*.8
mx,my=0,-.045; r=np.hypot(X-mx,Y-my); im+=np.exp(-(r/.15)**2)[...,None]*np.array([190,110,90])*.35+np.exp(-(r/.30)**2)[...,None]*np.array([90,40,130])*.6
im*=(1-.75*np.clip(np.hypot(X*1.0,Y*1.5)/.62,0,1)**2.4)[...,None]
st=Image.new('RGB',(W,H)); d=ImageDraw.Draw(st)
for _ in range(800):
    a,b=rg.random()*W,rg.random()*H; q=k*rg.choice([.7,1,1.5,2.3],p=[.5,.32,.14,.04]); h=int(rg.uniform(90,255)); d.ellipse((a-q,b-q,a+q,b+q),fill=(h,int(h*.94),int(h*rg.uniform(.75,1))))
def funkel(a,b,l,farbe=(255,226,165)):
    a*=W;b*=H;l*=k
    for dx,dy in ((l,0),(0,l)): d.polygon([(a-dx,b-dy),(a+(l*.055 if dy else 0),b+(l*.055 if dx else 0)),(a+dx,b+dy),(a-(l*.055 if dy else 0),b-(l*.055 if dx else 0))],fill=farbe)
    d.ellipse((a-l*.1,b-l*.1,a+l*.1,b+l*.1),fill=(255,250,235))
def bild(pk,li):          # Sternbilder: Orion rechts, Grosser Wagen links
    for i,j in li: d.line([(pk[i][0]*W,pk[i][1]*H),(pk[j][0]*W,pk[j][1]*H)],fill=(120,96,130),width=max(1,round(2*k)))
    for a,b in pk: funkel(a,b,20)
bild([(.020,.60),(.050,.535),(.078,.575),(.106,.61),(.113,.70),(.155,.715),(.163,.625)],[(0,1),(1,2),(2,3),(3,4),(4,5),(5,6),(6,3)])
bild([(.862,.50),(.925,.535),(.884,.655),(.897,.645),(.910,.635),(.872,.80),(.935,.775)],[(0,2),(1,4),(2,3),(3,4),(2,5),(4,6),(0,1),(5,6)])
for a,b,l in ((.27,.13,46),(.735,.17,52),(.33,.30,24),(.80,.36,26),(.205,.50,30),(.77,.09,20)): funkel(a,b,l)
im=np.clip(im,0,255)+np.asarray(st).astype(float)+1.1*np.asarray(st.filter(ImageFilter.GaussianBlur(7*k))).astype(float)
g=Image.fromarray(np.clip(im,0,255).astype('u1')); g.paste(v,(0,0),v)
d=ImageDraw.Draw(g)
def zeile(t,datei,gr,ym,farbe,sp=0):
    f=ImageFont.truetype(F+datei,round(gr*k)); b=sum(f.getlength(c)+sp*k for c in t)-sp*k if sp else f.getlength(t); s=Image.new('RGBA',(W,H)); e=ImageDraw.Draw(s); a=(W-b)/2
    for q in ((t,) if not sp else t): e.text((a,ym*H),q,font=f,fill=farbe,anchor='lm'); a+=f.getlength(q)+sp*k
    sch=Image.new('RGBA',(W,H),(8,3,22,0)); sch.putalpha(s.getchannel('A').filter(ImageFilter.GaussianBlur(9*k)).point(lambda p:min(255,int(p*2.2)))); g.paste(sch,(0,0),sch); g.paste(s,(0,0),s)
zeile('LUXURY ASTROLOGY GUIDE','Cinzel-SemiBold.ttf',50,.555,(246,214,150,255),13)
zeile('Személyes horoszkóp  ·  Párelemzés  ·  Saját MI-asztrológus','CormorantGaramond-SemiBold.ttf',54,.893,(250,240,226,255))
a=np.asarray(g).astype(float); hell=Image.fromarray(np.clip((a-185)*2.2,0,255).astype('u1')); a+=.34*np.asarray(hell.filter(ImageFilter.GaussianBlur(14*k))).astype(float)+.24*np.asarray(hell.filter(ImageFilter.GaussianBlur(48*k))).astype(float)
a+=rg.normal(0,1.3,(H,W,1)); Image.fromarray(np.clip(a,0,255).astype('u1')).save(Z)
