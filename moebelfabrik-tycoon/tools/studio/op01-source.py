"""OP-01 install data. No upload.
  op01-source.py info <manifest.json> [file.glb]   compact calibration block for op01-install.luau
  op01-source.py boxes <manifest.json>             collision boxes as compact text (rbxmx upload is refused by Open Cloud)
  op01-source.py hulls <out.rbxmx> <manifest.json>[@Lot] ...   collision boxes as invisible anchored Parts
Blender metres (x,y,z) -> studs origin(4600,0,0) + (x,z,-y)/.28"""
import json,sys,math,collections
from pathlib import Path
from xml.sax.saxutils import escape
S=.28; ORIGIN=(4600,0,0)
net=json.loads((Path(__file__).resolve().parents[2]/'assets/wm01/network.json').read_text())
lots={r[0]:r[1:] for r in net['lots']}
def info(path,file=None):
    m=json.loads(Path(path).read_text(encoding='utf8')); o={k:v for k,v in m['objects'].items() if not file or v.get('file','').endswith(file)}
    names=sorted(o); a=max(names,key=lambda n:max(o[n]['size']))
    looks=collections.defaultdict(set)
    for n,v in o.items():
        mat=v.get('material','SmoothPlastic'); t=round(v.get('transparency',0),2)
        if mat!='SmoothPlastic' or t: looks[f'{mat}|{t}'].add(n.rsplit('_',1)[1] )
    clash={h for h in {n.rsplit('_',1)[1] for n in o} if len({(v.get('material','SmoothPlastic'),round(v.get('transparency',0),2)) for n,v in o.items() if n.endswith(h)})>1}
    out=dict(count=len(o),anchor=a,at=[round(c,5) for c in o[a]['center']],
      sumC=[round(sum(v['center'][i] for v in o.values()),3) for i in range(3)],
      sumS=[round(sum(v['size'][i] for v in o.values()),3) for i in range(3)],
      tris=sum(v['triangles'] for v in o.values()),looks={k:sorted(v) for k,v in looks.items()},ambiguous=sorted(clash),frame=m.get('frame'))
    print(json.dumps(out,separators=(',',':')))
def cf(x,y,z,a):
    c,s=math.cos(math.radians(a)),math.sin(math.radians(a))
    return (ORIGIN[0]+x/S,ORIGIN[1]+z/S,ORIGIN[2]-y/S),(c,0,s,0,1,0,-s,0,c)
def hulls(out,specs):
    items=[];ref=0
    for spec in specs:
        path,_,plot=spec.partition('@'); m=json.loads(Path(path).read_text(encoding='utf8'))
        for r in m.get('collision',[]):
            (x,y,z),(w,d,h),a=r['center'],r['size'],r.get('yaw',0)
            if plot:
                px,py,pa=lots[plot]; t=math.radians(pa); x,y=px+x*math.cos(t)-y*math.sin(t),py+x*math.sin(t)+y*math.cos(t); z+=.028*py; a+=pa
            p,R=cf(x,y,z,a); ref+=1
            mat=''.join(f'<{k}>{v:.6f}</{k}>' for k,v in zip(('X','Y','Z','R00','R01','R02','R10','R11','R12','R20','R21','R22'),p+R))
            size=''.join(f'<{k}>{max(v,.02)/S:.5f}</{k}>' for k,v in zip('XYZ',(w,h,d)))
            items.append(f'<Item class="Part" referent="P{ref}"><Properties><string name="Name">{escape(r.get("name","Hull"))}</string><bool name="Anchored">true</bool><bool name="CanTouch">false</bool><bool name="CastShadow">false</bool><float name="Transparency">1</float><CoordinateFrame name="CFrame">{mat}</CoordinateFrame><Vector3 name="size">{size}</Vector3></Properties></Item>')
    name=Path(out).stem
    Path(out).write_text(f'<roblox version="4"><Item class="Model" referent="M0"><Properties><string name="Name">{name}</string></Properties>{"".join(items)}</Item></roblox>',encoding='utf8')
    print(name,len(items),'Quader')
def boxes(path,plot=None):
    "Compact text for op01-hulls.luau: name-prefix header, then x,y,z,w,d,h,yaw in cm and tenths of a degree."
    m=json.loads(Path(path).read_text(encoding='utf8')); g=collections.defaultdict(list)
    for r in m.get('collision',[]):
        v=[round(c*100) for c in r['center']+r['size']]+[round(r.get('yaw',0)*10)]
        g[r.get('name','Hull').rstrip('0123456789').rstrip('_') or 'Hull'].append(','.join(map(str,v)))
    print(sum(map(len,g.values())),'Quader'); print('|'.join(k+':'+';'.join(v) for k,v in g.items()))
if sys.argv[1]=='boxes': boxes(*sys.argv[2:])
elif sys.argv[1]=='info': info(*sys.argv[2:])
else: hulls(sys.argv[2],sys.argv[3:])
