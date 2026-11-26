import sys,math,bpy,random; sys.path.insert(0,'/workspace/projects/0592bfac-e646-47e8-af07-49c8ff51afd7/cyc'); from lib import *
s=reset()
S=mat('steel',(0.8,0.82,0.85),metal=1,rough=0.15); Y=mat('yel',(1.0,0.72,0.02),metal=0.6,rough=0.18,coat=0.6)
HOT=mat('hot',(1.0,0.3,0.05),metal=0.7,rough=0.25,emit=0.0); BLU=mat('blu',(0.1,0.55,1.0),metal=0.7,rough=0.15,coat=0.6)
AIR=mat('air',(0.05,0.45,1.0),emit=2.0); EX=mat('ex',(1.0,0.2,0.0),emit=2.5)
lights()
def E(name,loc=(0,0,0),rot=(0,0,0),parent=None):
    e=bpy.data.objects.new(name,None); bpy.context.collection.objects.link(e); e.location=loc; e.rotation_euler=rot; e.parent=parent; return e
FPS=30
def sm(x): x=min(max(x,0),1); return x*x*(3-2*x)
def rps(t): return 0.35+1.6*sm((t-3.0)/2.0)   # visible rev/s (idle -> boost)
import functools
@functools.lru_cache(None)
def ang(f): return 0.0 if f<=0 else ang(f-1)+2*math.pi*rps(f/FPS)/FPS
for k in range(0,301,40): ang(k)
rot=E('rotor')
sh=cyl('shaft',0.07,2.2,rot=(0,math.pi/2,0)); assign(sh,S); sh.parent=rot
def wheel(x,m,cone,sgn):
    hub=cyl('hub',0.18,0.5,loc=(x,0,0),rot=(0,math.pi/2,0)); assign(hub,m); hub.parent=rot
    hub.modifiers['bev'].width=0.05
    bp=cyl('back',0.74,0.04,loc=(x+0.2*(1 if x>0 else -1),0,0),rot=(0,math.pi/2,0),verts=64); assign(bp,m); bp.parent=rot
    nose=cyl('nose',0.12,0.3,loc=(x-0.3*(1 if x>0 else -1),0,0),rot=(0,math.pi/2,0)); assign(nose,S); nose.parent=rot
    for k in range(14):
        a=k*2*math.pi/14
        bl=box('blade',(0.36,0.03,0.56),loc=(x,0.45*math.cos(a),0.45*math.sin(a))); assign(bl,m); bl.parent=rot
        bl.rotation_mode='ZYX'; bl.rotation_euler=(a-math.pi/2,0,sgn*0.35)
wheel(-0.95,BLU,0,1); wheel(0.95,HOT,0,-1)
spin(rot,'X',ang,step=2)
# center bearing housing
bh=cyl('bh',0.3,0.8,rot=(0,math.pi/2,0)); assign(bh,Y)
# cutaway glass scrolls
glass=bpy.data.materials.new('glass'); glass.use_nodes=True; b=glass.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(0.8,0.95,1,1); b.inputs['Alpha'].default_value=0.18; b.inputs['Roughness'].default_value=0.05
# flow particles: air enters compressor along -X axis then exits up; exhaust enters turbine radially, exits +X
random.seed(3)
def particle(m,path,phase,speed,t_on):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.07,segments=12,ring_count=8); p=bpy.context.object; assign(p,m)
    for f in range(1,301,2):
        t=f/FPS; v=rps(t)/1.95
        u=(phase+ (t*speed*(0.4+v)))%1.0
        p.location=path(u); p.keyframe_insert('location',frame=f)
        sc=0.0 if t<t_on else 1.0; p.scale=(sc,sc,sc); p.keyframe_insert('scale',frame=f)
def air(u):
    if u<0.5: x=-2.6+u/0.5*1.4; return (x, 0.15*math.sin(u*40), 0.15*math.cos(u*40))
    w=(u-0.5)/0.5; a=w*math.pi*1.2; r=0.5+w*0.5; return (-0.95, r*math.cos(a), r*math.sin(a))
def exh(u):
    if u<0.5: w=u/0.5; a=w*math.pi*1.2; r=1.0-w*0.5; return (0.95, r*math.cos(a), r*math.sin(a))
    x=0.95+(u-0.5)/0.5*1.7; return (x, 0.15*math.sin(u*40), 0.15*math.cos(u*40))
for i in range(26):
    particle(AIR,air,i/26,0.5,0.0)
    particle(EX,exh,i/26,0.5,0.0)
bpy.ops.mesh.primitive_plane_add(size=30,location=(0,0,-1.3)); bpy.context.object.is_shadow_catcher=True
cam,tgt=camera((3.0,-4.6,2.0),(0,0,0),lens=38)
for f,loc in ((1,(3.2,-4.4,2.3)),(300,(2.2,-5.2,1.7))):
    cam.location=loc; cam.keyframe_insert('location',frame=f)
