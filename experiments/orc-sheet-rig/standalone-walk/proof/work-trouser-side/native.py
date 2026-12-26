from pathlib import Path
import sys,json,re,ctypes as C,ctypes.util,itertools,hashlib
from xml.etree import ElementTree as ET
import numpy as np
from PIL import Image,ImageDraw
w=Path(sys.argv[1]);stock=w/'stock';cand=w/'candidate';out=w/'native';out.mkdir(exist_ok=True)
runtime={float(p):[pins,affines] for p,pins,affines in json.loads((w/'samples.json').read_text())}
assert len(runtime)==69
ET.register_namespace('','http://www.w3.org/2000/svg');ET.register_namespace('xlink','http://www.w3.org/1999/xlink')
def extract(root):
 h=(root/'player.template.html').read_bytes();hits=re.findall(rb'<svg\b.*?</svg>',h,re.S); assert len(hits)==1
 return hits[0]
raw=[extract(stock),extract(cand)]
def at(x,phase,style,mark=False):
 doc=ET.fromstring(x);mats=runtime[phase][1];seen=set();choice=dict(zip(('hair','cloak','shirt','lower'),style))
 if mark:
  g=next(e for e in doc.iter() if e.get('id')=='art-near-thigh')
  skin=[e for e in g.iter() if e.get('data-material')=='skin'];assert len(skin)==1
  skin[0].set('fill','#ff00ff')
 for e in doc.iter():
  eid=e.get('id','');follow=None
  if eid.startswith('bone-'):follow=eid[5:];seen.add(follow)
  elif e.get('data-category'):
   follow=e.attrib['data-follow']
   if eid=='wardrobe-lower-neutral-waist' or e.get('data-variant')==choice[e.attrib['data-category']]:e.attrib.pop('display',None)
   else:e.set('display','none')
  if follow is not None:e.set('transform','matrix('+','.join(map(str,mats[follow]))+')')
 assert seen==set(mats)
 return ET.tostring(doc,encoding='utf-8')
def setup(l,n,args,ret):
 f=getattr(l,n);f.argtypes=args;f.restype=ret;return f
R=C.CDLL(ctypes.util.find_library('rsvg-2'));CR=C.CDLL(ctypes.util.find_library('cairo'));GO=C.CDLL(ctypes.util.find_library('gobject-2'))
P=C.c_void_p;I=C.c_int;D=C.c_double
class Rect(C.Structure):_fields_=[('x',D),('y',D),('width',D),('height',D)]
new=setup(R,'rsvg_handle_new_from_data',[C.c_char_p,C.c_size_t,C.POINTER(P)],P);draw=setup(R,'rsvg_handle_render_document',[P,P,C.POINTER(Rect),C.POINTER(P)],I)
surface=setup(CR,'cairo_image_surface_create',[I,I,I],P);context=setup(CR,'cairo_create',[P],P);data=setup(CR,'cairo_image_surface_get_data',[P],P);stride=setup(CR,'cairo_image_surface_get_stride',[P],I);flush=setup(CR,'cairo_surface_flush',[P],None)
free_ctx=setup(CR,'cairo_destroy',[P],None);free_surf=setup(CR,'cairo_surface_destroy',[P],None);free_handle=setup(GO,'g_object_unref',[P],None)
def ras(x,s=1):
 ww=280*s;hh=412*s;e=P();hd=new(x,len(x),C.byref(e));sf=surface(0,ww,hh);ct=context(sf)
 assert hd and draw(hd,ct,C.byref(Rect(0,0,ww,hh)),C.byref(e))
 flush(sf);st=stride(sf);arr=np.frombuffer(C.string_at(data(sf),hh*st),dtype=np.uint8).reshape(hh,st)[:,:ww*4].reshape(hh,ww,4).copy()
 free_ctx(ct);free_surf(sf);free_handle(hd);return arr
def alpha(ar):return ar[:,:,3]
def rgba(ar):return Image.frombytes('RGBA',(ar.shape[1],ar.shape[0]),ar.tobytes(),'raw','BGRa')
def region(phase,s):
 a,b,c,d,e,f=runtime[phase][1]['near-thigh'];m=np.array([[a,c],[b,d]])
 yy,xx=np.mgrid[:412*s,:280*s]
 q=np.linalg.inv(m) @ np.stack(((xx.ravel()+.5)/s-12-e,(yy.ravel()+.5)/s+58-f))
 x=q[0].reshape(yy.shape);y=q[1].reshape(yy.shape)
 return (x<150)&(y>=314)&(y<=358)
def measure(phase,sty,s,mark=False,ret=False):
 a,b=[ras(at(x,phase,sty),s) for x in raw]
 changed=(a!=b).any(axis=2);new_outer=(alpha(a)<128)&(alpha(b)>=128);lost=(alpha(a)>=128)&(alpha(b)<128)
 rec=dict(phase=phase,style=sty,scale=s,changed=int(changed.sum()),newOuter=int(new_outer.sum()),lostOuter=int(lost.sum()))
 if mark:
  ma,mb=[ras(at(x,phase,sty,True),s) for x in raw]
  # Sentinel color only changes the single original skin fill. Counts include visible AA pixel contribution larger than 20 channel levels.
  ra=(np.abs(a.astype(np.int16)-ma.astype(np.int16)).max(axis=2)>20);rb=(np.abs(b.astype(np.int16)-mb.astype(np.int16)).max(axis=2)>20)
  z=region(phase,s)
  rec.update(before=int((ra&z).sum()),after=int((rb&z).sum()),newSkin=int((rb&~ra&z).sum()),beforeAll=int(ra.sum()),afterAll=int(rb.sum()))
 if ret:return rec,a,b
 return rec
primary=('crop','none','bare','work')
rows=[]
for p in sorted(runtime):
 row=measure(p,primary,2,True)
 rows.append(row)
 if p in [0,8,16,24,31.875]:print('primary',row,flush=True)
(out/'primary.json').write_text(json.dumps(rows,indent=2))
red=[r for r in rows if r['before'] and r['phase'].is_integer() and 0<=r['phase']<32]
print('fixed? red keys',[(r['phase'],r['before'],r['after']) for r in red],flush=True)
print('summary primary',len(rows),sum(x['before'] for x in rows),sum(x['after'] for x in rows),sum(x['newSkin'] for x in rows),sum(x['newOuter'] for x in rows),sum(x['lostOuter'] for x in rows),flush=True)
# Full native scale proof for all 81 wardrobe mixes at representative phases, including all work mixtures at peak red.
pmax=max(rows,key=lambda r:r['before'])['phase']
phases=sorted(set([0.,pmax,8.5,16.,24.5,31.875]))
combos=list(itertools.product(('mane','crop','bald'),('trail','ash','none'),('bare','work','vest'),('wrap','work','neutral')))
mixes=[]
for i,sty in enumerate(combos):
 for p in phases:
  rec=measure(p,sty,1,sty[-1]=='work')
  if sty[-1]!='work':assert rec['changed']==0,(sty,p,rec)
  mixes.append(rec)
 if i%9==0:print('mixes',i+1,len(mixes),flush=True)
(out/'mixes.json').write_text(json.dumps(mixes,indent=2))
print('mix summary',len(mixes),sum(r['changed']>0 for r in mixes),sum(r.get('newSkin',0) for r in mixes),sum(r['newOuter'] for r in mixes),sum(r['lostOuter'] for r in mixes),flush=True)
# Real matched before/after whole and local crops at four most exposed keys.
tops=sorted(red,key=lambda r:r['before'],reverse=True)[:6]
sheet=Image.new('RGB',(max(1,len(tops))*160,310),'#ddd9ca');d=ImageDraw.Draw(sheet)
for i,r in enumerate(tops):
 p=r['phase'];rec,a,b=measure(p,primary,2,True,True)
 d.text((i*160+4,5),f"q{p:g} {r['before']}→{r['after']}",fill='#141414')
 for y,im in ((20,rgba(a)),(164,rgba(b))):
  im.thumbnail((155,140),Image.Resampling.LANCZOS);sheet.paste(im,(i*160+(160-im.width)//2,y),im)
sheet.save(out/'whole-pairs.png')
local=Image.new('RGB',(max(1,len(tops))*140,250),'#ddd9ca');d=ImageDraw.Draw(local)
for i,r in enumerate(tops):
 p=r['phase'];rec,a,b=measure(p,primary,2,True,True);m=runtime[p][1]['near-thigh'];x=(m[0]*130+m[2]*337+m[4]+12)*2;y=(m[1]*130+m[3]*337+m[5]-58)*2
 d.text((i*140+4,5),f"q{p:g} before/after",fill='#141414')
 for y0,ar in ((20,a),(135,b)):
  im=rgba(ar).crop((round(x)-40,round(y)-36,round(x)+40,round(y)+36)).resize((130,110),Image.Resampling.NEAREST);local.paste(im,(i*140+5,y0),im)
local.save(out/'local-pairs.png')
