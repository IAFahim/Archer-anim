
import argparse
import hashlib
import json
import math
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from xml.sax.saxutils import quoteattr

RIG_ID = "orc.sheet.modular.v1"
SVG = "{http://www.w3.org/2000/svg}"
FLAGS = {"d", "fill", "fill-rule", "stroke", "stroke-width", "stroke-linejoin", "stroke-linecap"}
PATH_DATA = re.compile(r"[MmZzLlHhVvCcSsQqTtAaEe0-9.,\s+\-]+")
COLOR = re.compile(r"(?:#[0-9a-fA-F]{3,8}|none)")
LINE_JOIN = {"round", "miter", "bevel"}
LINE_CAP = {"butt", "round", "square"}
RULE = {"evenodd", "nonzero"}

def dumps(value, **kw):
    return json.dumps(value, ensure_ascii=True, allow_nan=False, **kw)

def pretty(value):
    return (dumps(value, indent=2) + "\n").encode()

def action_bytes(value):
    head={k:v for k,v in value.items() if k!="keys"}
    keys=",\n".join("    "+dumps(v,separators=(',',':')) for v in value["keys"])
    return (dumps(head,indent=2).rstrip()[:-2]+',\n  "keys": [\n'+keys+'\n  ]\n}\n').encode()

def binding(pivots, pin_names, schema):
    names = [p["id"] for p in pivots["parts"]]
    bind = {}
    for p in pivots["parts"]:
        end = p["attachment_name"]
        bind[p["id"]] = [pin_names.index(p["pivot_name"]), pin_names.index(end) if end else None,
                          p["pivot_xy"], p["attachment_xy"]]
    guide = [pivots["guide_pivots"][k]["xy"] for k in ("scapulaN", "scapulaF")]
    return {"id": RIG_ID, "partNames": names, "pinNames": pin_names, "guide": guide, "bind": bind, "actionSchema": schema}

def solve(a, b, orig, end):
    u, v = a
    x, y = orig
    if b is None:
        return [1, 0, 0, 1, u-x, v-y]
    X, Y = end[0]-x, end[1]-y
    A, B = b[0]-u, b[1]-v
    L, R = math.hypot(X,Y), math.hypot(A,B)
    if min(L,R) < .005:
        raise ValueError("Coincident binding or pose points")
    p,q,z,s,g = X/L,Y/L,A/R,B/R,R/L
    aa,bb,cc,dd = z*g*p+s*q,s*g*p-z*q,z*g*q-s*p,s*g*q+z*p
    return [aa,bb,cc,dd,u-aa*x-cc*y,v-bb*x-dd*y]

def rebake(raw, q, rig):
    if type(q) is not int or not 0 <= q < len(raw["keys"]):
        raise ValueError("Unknown key")
    key = raw["keys"][q]
    pins = key["pins"]
    key["affines"] = [solve(pins[l], pins[r] if r is not None else None, x, y)
                      for l,r,x,y in rig["bind"].values()]


MIN_SPAN = .005
PROOF_GUARD = 2e-8
AFFINE_VIEW_TOL = .003
MAX_SUBDIVISIONS = 60000
CANVAS = ((-12,58),(268,58),(-12,470),(268,470))

def slope(a,b):
    return 0 if a*b<=0 else 2*a*b/(a+b)

def difference(a,b):
    return tuple(x-y for x,y in zip(a,b))

def tangent(p,i,j,k,l):
    return tuple(slope(p[j][l][axis]-p[i][l][axis],p[k][l][axis]-p[j][l][axis]) for axis in (0,1))

def controls(p,i,j,k,l,r,s):
    beg,end=difference(p[j][s],p[j][r]),difference(p[k][s],p[k][r])
    dm=difference(tangent(p,i,j,k,s),tangent(p,i,j,k,r))
    dn=difference(tangent(p,j,k,l,s),tangent(p,j,k,l,r))
    return (beg,tuple(beg[i]+dm[i]/3 for i in (0,1)),tuple(end[i]-dn[i]/3 for i in (0,1)),end)

def between(a,b):
    return tuple((x+y)*.5 for x,y in zip(a,b))

def separated(points,work):
    todo=[(points,0)]
    floor=MIN_SPAN+PROOF_GUARD
    while todo:
        work[0]+=1
        if work[0]>MAX_SUBDIVISIONS:
            return False
        p,d=todo.pop()
        box=[max(min(q),-max(q),0) for q in zip(*p)]
        if math.hypot(*box)>=floor:
            continue
        if d>=25:
            return False
        a,b,c=(between(p[j],p[j+1]) for j in range(3))
        h,k=between(a,b),between(b,c)
        m=between(h,k)
        if math.hypot(*m)<floor:
            return False
        todo.extend((((p[0],a,h,m),d+1),((m,k,c,p[3]),d+1)))
    return True

def verify_paths(raw,rig):
    pins=[key["pins"] for key in raw["keys"]]
    n=len(pins)
    at=(lambda i:i%n) if raw["loop"] else (lambda i:min(max(i,0),n-1))
    work=[0]
    for i in range(n if raw["loop"] else n-1):
        for name,(l,r,_,__) in rig["bind"].items():
            if r is not None and not separated(controls(pins,at(i-1),i,at(i+1),at(i+2),l,r),work):
                raise ValueError(f"Cannot certify distinct joint pins for {name} from key {i} to {at(i+1)}.")

def check_affine(cache,recovered):
    a,b,c,d,e,g=difference(cache,recovered)
    return all(math.hypot(a*x+c*y+e,b*x+d*y+g)<=AFFINE_VIEW_TOL for x,y in CANVAS)



def check_schema(value,spec,path="$"):
    t=spec.get("type")
    numeric=type(value) is int or type(value) is float and math.isfinite(value)
    ok=(t is None or
        t=="object" and type(value) is dict or
        t=="array" and type(value) is list or
        t=="integer" and numeric and (type(value) is int or value.is_integer()) or
        t=="number" and numeric or
        t=="boolean" and type(value) is bool or
        t=="string" and type(value) is str)
    def invalid(hint):
        raise ValueError(f"Invalid action {path}: {hint}.")
    if not ok:
        invalid("expected "+t)
    if "const" in spec and (type(value) is not type(spec["const"]) or value!=spec["const"]):
        invalid("unexpected value")
    if numeric and (("minimum" in spec and value<spec["minimum"]) or ("maximum" in spec and value>spec["maximum"])):
        invalid("number out of range")
    if t=="string":
        if not spec.get("minLength",0)<=len(value)<=spec.get("maxLength",math.inf) or ("pattern" in spec and not re.search(spec["pattern"],value)):
            invalid("string does not match contract")
    if t=="array":
        if not spec.get("minItems",0)<=len(value)<=spec.get("maxItems",math.inf):
            invalid("wrong array length")
        if "items" in spec:
            for i,item in enumerate(value):
                check_schema(item,spec["items"],f"{path}[{i}]")
    if t=="object":
        for k in spec.get("required",()):
            if k not in value:
                invalid("missing "+k)
        for k,v in spec.get("properties",{}).items():
            if k in value:
                check_schema(value[k],v,path+"."+k)


def check(raw, rig):
    check_schema(raw,rig["actionSchema"])
    if raw["rig"] != rig["id"] or raw["partNames"] != rig["partNames"] or raw["pinNames"] != rig["pinNames"]:
        raise ValueError("Part or pin order does not match the rig")
    n = len(raw["keys"])
    clock = raw["clock"]
    if clock["durationTicks"] != (n if raw["loop"] else n-1):
        raise ValueError("Action clock")
    for qi,key in enumerate(raw["keys"]):
        if key["tick"] != qi:
            raise ValueError(f"Unexpected tick at key {qi}")
        pins,matrices=key["pins"],key["affines"]
        for k,(name,(l,r,[x,y],end)) in enumerate(rig["bind"].items()):
            canonical=solve(pins[l],pins[r] if r is not None else None,(x,y),end)
            if not check_affine(matrices[k],canonical):
                raise ValueError(f"Cached affine disagrees with pins for {name} at key {qi}. Rebake that key.")
            a,b,c,d,e,g = matrices[k]
            def dist(x,y,target):
                return math.hypot(a*x+c*y+e-target[0],b*x+d*y+g-target[1])
            if dist(x,y,pins[l]) > .013 or (r is not None and (dist(*end,pins[r]) > .013 or math.dist(pins[l],pins[r]) < .005)):
                raise ValueError(f"Pin and matrix disagree at key {qi}; rebake only that key")
    verify_paths(raw,rig)

def plain_vector(data):
    if len(data)>300000 or re.search(br"<!DOCTYPE|<!ENTITY",data,re.I):
        raise ValueError("Not a plain wardrobe SVG")
    root=ET.fromstring(data)
    parts=[x for x in root if x.tag==SVG+"path"]
    if root.tag!=SVG+"svg" or not 1<=len(parts)<=100:
        raise ValueError("Editable preview accepts only plain SVG paths")
    items=[]
    for p in parts:
        keep={}
        for n,s in p.attrib.items():
            s=s.strip()
            approved= n in FLAGS and (
                PATH_DATA.fullmatch(s) if n=="d" else
                COLOR.fullmatch(s) if n in ("fill","stroke") else
                re.fullmatch(r"[0-9.]+",s) if n=="stroke-width" else
                s in RULE if n=="fill-rule" else s in LINE_JOIN if n=="stroke-linejoin" else s in LINE_CAP
            )
            if approved:
                keep[n]=s
        if "d" in keep:
            items.append("<path "+" ".join(n+"="+quoteattr(s) for n,s in keep.items())+"/>")
    if not items:
        raise ValueError("No safe vector path found")
    return "".join(items)

def art_replace(template,asset_id,data):
    from html.parser import HTMLParser
    class Scan(HTMLParser):
        def __init__(self):
            super().__init__(convert_charrefs=False)
            self.lines=[0]
            for m in re.finditer("\n",template):
                self.lines.append(m.end())
            self.depth=0
            self.found=None
            self.during=None
        def off(self):
            line,col=self.getpos()
            return self.lines[line-1]+col
        def handle_starttag(self,tag,attrs):
            if self.during is not None and tag=="g":
                self.depth+=1
            if tag=="g" and dict(attrs).get("id")=="art-"+asset_id:
                if self.found or self.during:
                    raise ValueError("Duplicate art group")
                self.during=self.off()+len(self.get_starttag_text())
                self.depth=1
        def handle_endtag(self,tag):
            if self.during is not None and tag=="g":
                self.depth-=1
                if self.depth==0:
                    self.found=self.during,self.off()
                    self.during=None
    s=Scan();s.feed(template)
    if s.found is None:
        raise ValueError("No matching art group")
    i,j=s.found
    return template[:i]+plain_vector(data)+template[j:]

def render(template,runtime,ui,pivots,wardrobes,actions,schema,replacements=()):
    if not actions or actions[0]["id"]!="walk" or len({a["id"] for a in actions})!=len(actions):
        raise ValueError("One canonical Walk action required")
    rig=binding(pivots,actions[0]["pinNames"],schema)
    for item in actions:
        check(item,rig)
    editable={Path(x["file"]).name:x["id"] for x in wardrobes["wardrobe_masters"]}
    txt=template
    for name,data in replacements:
        if name not in editable:
            raise ValueError("That file is not a flat wardrobe slot: "+name)
        txt=art_replace(txt,editable[name],data)
    policy={"rig":rig,"defaultAction":"walk","actions":actions}
    core=dumps(policy,separators=(",",":")).replace("<",r"\u003c")
    inserts={"/*__ORC_RUNTIME__*/":runtime.strip(),"/*__ORC_EXPORT__*/":"const ORC_EXPORT="+core+";","/*__ORC_UI__*/":ui.strip()}
    for needle,val in inserts.items():
        if txt.count(needle)!=1:
            raise ValueError("Expected one "+needle)
        txt=txt.replace(needle,val)
    return txt.encode()

def main():
    p=argparse.ArgumentParser(description="Build a deterministic, self-contained Orc preview from editable sources.")
    p.add_argument("--output",default="preview.html")
    p.add_argument("--replace-art",action="append",default=[])
    p.add_argument("--rebake",nargs=2,metavar=("ACTION","KEY"),help="Update only one edited key's affine cache, then build.")
    p.add_argument("--check",action="store_true",help="Compare output bytes; do not overwrite.")
    args=p.parse_args()
    dir=Path(__file__).resolve().parent
    rd=lambda name:(dir/name).read_text(encoding="utf-8")
    dj=lambda name:json.loads(rd(name))
    wards,pivots=dj("wardrobe-map.json"),dj("pivots.json")
    schema=dj("action-schema.json")
    names=sorted((dir/"actions").glob("*.action.json"),key=lambda p:(p.name!="walk.action.json",p.name))
    actions=[json.loads(path.read_text(encoding="utf-8")) for path in names]
    if args.rebake:
        if args.check:
            raise ValueError("--rebake writes the selected action; do not combine with --check")
        id,q=args.rebake
        idx=next(i for i,item in enumerate(actions)if item["id"]==id)
        rig=binding(pivots,actions[0]["pinNames"],schema)
        check_schema(actions[idx],schema)
        rebake(actions[idx],int(q),rig); check(actions[idx],rig)
        names[idx].write_bytes(action_bytes(actions[idx]))
    payload=render(rd("player.template.html"),rd("action-runtime.js"),rd("player-ui.js"),pivots,wards,actions,schema,
                   [(Path(f).name,Path(f).read_bytes()) for f in args.replace_art])
    path=Path(args.output)
    if args.check:
        if path.read_bytes()!=payload:
            raise SystemExit("Preview is not up to date.")
    else:
        path.write_bytes(payload)
    print(hashlib.sha256(payload).hexdigest(),len(payload))

if __name__=="__main__":
    main()
