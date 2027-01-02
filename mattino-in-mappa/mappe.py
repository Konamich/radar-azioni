"""Disegna le mappe di dettaglio e le bandiere che servono a lavoro/regia.json."""
import json,io,sys,os,numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFilter,ImageEnhance
from comune import *
Image.MAX_IMAGE_PIXELS=None
src=Image.open(QUI+'/geo/NE2_HR_LC_SR_W_DR.tif').convert('RGB');mar=Image.open(QUI+'/geo/OB_LR.tif').convert('RGB');F=paesi()[0]
TUTTI=[p for f in F for p in(f['geometry']['coordinates'] if f['geometry']['type']=='MultiPolygon' else [f['geometry']['coordinates']])]
BB=[(min(c[0] for c in p[0]),min(c[1] for c in p[0]),max(c[0] for c in p[0]),max(c[1] for c in p[0])) for p in TUTTI]
def disegna(P,box,size,wd=0):
  w,s,e,n=box;m=Image.new('L',size,0);d=ImageDraw.Draw(m);T=lambda r:[((c[0]-w)/(e-w)*size[0],(n-c[1])/(n-s)*size[1]) for c in r]
  for p in P:
    if wd: [d.line(T(r),fill=255,width=wd) for r in p]
    else: d.polygon(T(p[0]),fill=255);[d.polygon(T(h),fill=0) for h in p[1:]]
  return m
def base(box,size):
  w,s,e,n=box;P=[p for p,b in zip(TUTTI,BB) if b[2]>w and b[0]<e and b[3]>s and b[1]<n]
  L=src.resize(size,Image.LANCZOS,box=((w+180)*60,(90-n)*60,(e+180)*60,(90-s)*60),reducing_gap=2);q=mar.width/360;M=mar.resize(size,Image.BICUBIC,box=((w+180)*q,(90-n)*q,(e+180)*q,(90-s)*q))
  L=ImageEnhance.Contrast(ImageEnhance.Color(L).enhance(1.25)).enhance(1.2)
  l=np.asarray(L,'f4')*np.array([.80,.77,.70],'f4');l=np.minimum(l,205)
  sea=np.array([10,38,84],'f4')+np.clip((np.asarray(M,'f4').mean(2,keepdims=True)-130)*.75,0,75)*np.array([.35,.62,.95],'f4')
  a=np.asarray(disegna(P,box,size).filter(ImageFilter.GaussianBlur(1)),'f4')[...,None]/255;r=l*a+sea*(1-a)
  b=np.asarray(disegna(P,box,size,2 if size[0]/(e-w)>30 else 1).filter(ImageFilter.GaussianBlur(.7)),'f4')[...,None]/255*.45
  return r*(1-b)+np.array([255,245,225],'f4')*b
def salva(a,f,**k): Image.fromarray(a.clip(0,255).astype('uint8')).save(f,**k)
def dettaglio(box,f):
  k=min(60,4096/(box[2]-box[0]),4096/(box[3]-box[1]));salva(base(box,(int((box[2]-box[0])*k),int((box[3]-box[1])*k))),f,quality=92)
def bandiera(c,f):
  import cairosvg
  P,b=poligoni(c);k=min(60,2800/max(b[2]-b[0],b[3]-b[1]));m=8/k;box=[max(-180,b[0]-m),max(-90,b[1]-m),min(180,b[2]+m),min(90,b[3]+m)];size=(int((box[2]-box[0])*k),int((box[3]-box[1])*k))
  A=base(box,size).mean(2);bl=np.asarray(Image.fromarray(A.clip(0,255).astype('uint8')).filter(ImageFilter.GaussianBlur(25)),'f4');sh=np.clip(1+(A-bl)/95,.55,1.3)[...,None]
  fl=Image.open(io.BytesIO(cairosvg.svg2png(url=f'{QUI}/node_modules/flag-icons/flags/4x3/{c}.svg',output_width=1600))).convert('RGB').resize(size,Image.LANCZOS)
  al=np.asarray(disegna(P,box,size).filter(ImageFilter.GaussianBlur(.8)),'f4')*.93;ln=np.asarray(disegna(P,box,size,max(2,round(k/12))).filter(ImageFilter.GaussianBlur(.6)),'f4');t=ln[...,None]/255
  salva(np.dstack([np.asarray(fl,'f4')*.93*sh*(1-t)+255*t,np.maximum(al,ln)]),f,compress_level=1);return box
if __name__=='__main__':
  if sys.argv[1]=='--mondo': salva(base((-180,-90,180,90),(8192,4096)),QUI+'/geo/mondo.jpg',quality=90);sys.exit()
  out=sys.argv[1];R=json.load(open(out+'/regia.json'));cod={c for s in R['scene'] for c in s['flags']}
  with ThreadPoolExecutor(4) as X:
    Z=[X.submit(dettaglio,s['box'],f"{out}/zona-{s['id']}.jpg") for s in R['scene'] if s.get('box')];B={c:X.submit(bandiera,c,f'{out}/f_{c}.png') for c in cod};[z.result() for z in Z];json.dump({c:b.result() for c,b in B.items()},open(out+'/bandiere.json','w'))
  print('MAPPE',len(Z),'BANDIERE',len(B))
