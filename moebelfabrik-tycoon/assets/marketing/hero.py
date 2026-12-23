"""The hero: Jonas' own Roblox avatar (R15), exported from Studio as OBJ. Front is -Y, metres."""
import bpy,math,sys
from pathlib import Path
from mathutils import Vector as V,Matrix as M
here=Path(__file__).resolve().parent
AV=here.parents[1]/'.local/marketing/avatar/avatar.obj'      # stays local: hat and glasses are catalogue items
K=.345 if 'thumb' in sys.argv else .30                                                        # metres per stud
T=lambda *p:M.Translation(V(p))
PART={1:'RightFoot',2:'RightLowerLeg',3:'RightUpperLeg',4:'LeftFoot',5:'LeftLowerLeg',6:'LeftUpperLeg',7:'LeftHand',8:'LeftLowerArm',9:'LeftUpperArm',10:'Head',11:'RightHand',12:'RightLowerArm',13:'RightUpperArm',14:'LowerTorso',15:'UpperTorso'}
# Joint positions read from the rig in Studio (studs, model origin)
RIG=dict(Root=(0,-.9,0),Neck=(0,.9,0),
    RightShoulder=(.916,.588,0),RightElbow=(1.254,.068,0),RightWrist=(1.462,-.603,-.205),
    LeftShoulder=(-.916,.588,0),LeftElbow=(-1.255,.068,0),LeftWrist=(-1.462,-.603,-.205),
    RightHip=(.5,-.9,0),RightKnee=(.5,-1.763,0),RightAnkle=(.5,-2.274,0),
    LeftHip=(-.5,-.9,0),LeftKnee=(-.5,-1.763,0),LeftAnkle=(-.5,-2.274,0))
J={k:V((-x,z,y))*K for k,(x,y,z) in RIG.items()}
OWN=dict(LowerTorso='Root',UpperTorso='Root',Head='Neck',Handle1='Neck',Handle2='Neck')
for q in('Left','Right'):OWN.update({q+'UpperArm':q+'Shoulder',q+'LowerArm':q+'Elbow',q+'Hand':q+'Wrist',q+'UpperLeg':q+'Hip',q+'LowerLeg':q+'Knee',q+'Foot':q+'Ankle'})

def picture(f,rough,proj=None):
    "Material from an image; proj=(width,height,z centre) paints it from the front instead of using the UV map."
    m=bpy.data.materials.new('Hero_'+Path(f).stem);m.use_nodes=True;t=m.node_tree;L=t.links.new
    p=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED');p.inputs['Roughness'].default_value=rough
    im=t.nodes.new('ShaderNodeTexImage');im.image=bpy.data.images.load(str(f));L(im.outputs[0],p.inputs['Base Color'])
    if proj:
        w,h,zc=proj;im.extension='EXTEND'
        tc,sp,cb=[t.nodes.new('ShaderNode'+n) for n in('TexCoord','SeparateXYZ','CombineXYZ')]
        L(tc.outputs['Object'],sp.inputs[0]);L(cb.outputs[0],im.inputs[0])
        for a,b,d,c in((0,0,w,0),(2,1,h,zc)):
            n=t.nodes.new('ShaderNodeMath');n.operation='MULTIPLY_ADD';n.inputs[1].default_value=1/d;n.inputs[2].default_value=.5-c/d
            L(sp.outputs[a],n.inputs[0]);L(n.outputs[0],cb.inputs[b])
    return m

def cloth(n,mat):
    if n=='UpperTorso':return picture(here/'overalls.png',.6,(1.90*K,1.80*K,.94*K))
    if n=='Head':
        m=picture(AV.parent/'Tmpgfxavatar1_diff.png',.42);t=m.node_tree;L=t.links.new;p=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED');base=p.inputs['Base Color'].links[0].from_socket
        add=lambda k:t.nodes.new('ShaderNode'+k);im=add('TexImage');im.image=bpy.data.images.load(str(here/'grin.png'));im.extension='CLIP'
        tc,sp,cb,lt,mu,mx=add('TexCoord'),add('SeparateXYZ'),add('CombineXYZ'),add('Math'),add('Math'),add('Mix');mx.data_type='RGBA'
        L(tc.outputs['Object'],sp.inputs[0]);L(cb.outputs[0],im.inputs[0])
        for a,b,d,c in((0,0,.86*K,0),(2,1,.473*K,.335*K)):
            q=add('Math');q.operation='MULTIPLY_ADD';q.inputs[1].default_value=1/d;q.inputs[2].default_value=.5-c/d;L(sp.outputs[a],q.inputs[0]);L(q.outputs[0],cb.inputs[b])
        lt.operation='LESS_THAN';lt.inputs[1].default_value=-.2*K;mu.operation='MULTIPLY';L(sp.outputs[1],lt.inputs[0]);L(lt.outputs[0],mu.inputs[0]);L(im.outputs[1],mu.inputs[1]);L(mu.outputs[0],mx.inputs[0])
        A=[q for q in mx.inputs if q.type=='RGBA'];L(base,A[0]);L(im.outputs[0],A[1]);L(next(q for q in mx.outputs if q.type=='RGBA'),p.inputs['Base Color']);return m
    if n=='Handle1':
        m=picture(AV.parent/'Handle1_diff.png',.75);t=m.node_tree;p=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED');h=t.nodes.new('ShaderNodeHueSaturation')
        h.inputs['Value'].default_value=2.7;h.inputs['Saturation'].default_value=1.05;t.links.new(p.inputs['Base Color'].links[0].from_socket,h.inputs['Color']);t.links.new(h.outputs[0],p.inputs['Base Color']);return m
    if n=='Handle2':return picture(AV.parent/'Handle2_diff.png',.12)
    if 'UpperArm' in n:return mat('23262F',.65)
    if 'Leg' in n or n=='LowerTorso':return mat('2F62D9',.65)
    return mat('6B3F24',.6) if 'Foot' in n else mat('F7CC2F',.42)

def pose(put,mat,hip,body,head,arms,legs):
    """hip point, body and head rotation;
    arms: side -> (hand target, elbow pole, hand twist), legs: side -> (thigh direction, shin direction, foot rotation)."""
    before=set(bpy.data.objects)
    bpy.ops.wm.obj_import(filepath=str(AV),forward_axis='NEGATIVE_Z',up_axis='Y',use_split_groups=True,use_split_objects=False)
    P={}
    for o in set(bpy.data.objects)-before:
        n=o.name.split('.')[0];n=PART[int(n[len('Tmpgfxavatar'):])] if n.startswith('Tmp') else n
        o.data.transform(M.Translation(-J[OWN[n]])@M.Scale(K,4)@M.Rotation(math.pi,4,'Z')@T(0,0,-600)@o.matrix_world)
        o.name='Hero_'+n;P[n]=o;o.data.materials.clear();o.data.materials.append(cloth(n,mat))
        for p in o.data.polygons:p.material_index=0;p.use_smooth=True
    B=T(*hip)@body;rot=lambda a,b:a.rotation_difference(b).to_matrix().to_4x4();at=lambda j:B@(J[j]-J['Root'])
    for n in('LowerTorso','UpperTorso'):put(P[n],B)
    for n in('Head','Handle1','Handle2'):put(P[n],M.Translation(at('Neck'))@head)
    c=T(0,0,1.0*K);put(P['Handle1'],M.Translation(at('Neck'))@head@c@M.Rotation(math.radians(-11),4,'X')@c.inverted())     # hat pushed back, light on the face
    for q,(target,pole,twist) in arms.items():               # two-bone reach, the palm ends on the target
        s=at(q+'Shoulder');u=J[q+'Elbow']-J[q+'Shoulder'];f=J[q+'Wrist']-J[q+'Elbow'];a,b=u.length,f.length+.33*K
        d=V(target)-s;l=min(d.length,(a+b)*.995);d.normalize()
        x=(a*a-b*b+l*l)/(2*l);h=max(0,a*a-x*x)**.5;p=V(pole);p=(p-d*p.dot(d)).normalized()
        e=s+d*x+p*h;g=(s+d*l-e).normalized();R=M.Rotation(math.radians(twist),4,g)@rot(f,g)
        put(P[q+'UpperArm'],M.Translation(s)@rot(u,e-s));put(P[q+'LowerArm'],M.Translation(e)@R);put(P[q+'Hand'],M.Translation(e+g*f.length)@R)
        print('ARM',q,'reach',round((V(target)-s).length,3),'max',round(a+b,3))
    for q,(td,sd,foot) in legs.items():
        h=at(q+'Hip');u=J[q+'Knee']-J[q+'Hip'];f=J[q+'Ankle']-J[q+'Knee'];td,sd=V(td).normalized(),V(sd).normalized();k=h+td*u.length
        put(P[q+'UpperLeg'],M.Translation(h)@rot(u,td));put(P[q+'LowerLeg'],M.Translation(k)@rot(f,sd));put(P[q+'Foot'],M.Translation(k+sd*f.length)@foot)
