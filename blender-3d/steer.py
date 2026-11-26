import sys,math,bpy; sys.path.insert(0,'/workspace/projects/0592bfac-e646-47e8-af07-49c8ff51afd7/cyc'); from lib import *
s=reset()
Y=mat('yel',(1.0,0.72,0.02),metal=0.6,rough=0.18,coat=0.6); P=mat('pink',(1.0,0.15,0.55),metal=0.5,rough=0.2,coat=0.6)
C=mat('cyan',(0.05,0.85,0.9),metal=0.5,rough=0.2,coat=0.6); S=mat('steel',(0.8,0.82,0.85),metal=1,rough=0.15)
R=mat('rub',(0.03,0.03,0.035),rough=0.55); BL=mat('blk',(0.04,0.04,0.05),rough=0.35,coat=0.8); RED=mat('red',(1,0.05,0.05),emit=2.0)
lights()
def E(name,loc=(0,0,0),rot=(0,0,0),parent=None):
    e=bpy.data.objects.new(name,None); bpy.context.collection.objects.link(e); e.location=loc; e.rotation_euler=rot; e.parent=parent; return e
FPS=30
def sm(x): x=min(max(x,0),1); return x*x*(3-2*x)
def theta(f):  # steering wheel angle (rad)
    t=f/FPS
    if t<1.5: return 0
    if t<3.5: return 2.4*sm((t-1.5)/1.2)            # turn left
    if t<6.5: return 2.4-4.8*sm((t-3.5)/1.6)         # swing right
    if t<8.5: return -2.4+2.4*sm((t-6.5)/1.4)        # back center
    return 0
RP=0.2
disp=lambda f: -theta(f)*RP*0.5
yaw=lambda f: theta(f)*0.17
# pinion + column (column tilted toward camera)
col=E('col',rot=(-0.5,0,0))
spin_root=E('spin',parent=col)
pin=gear('pinion',10,RP,0.32,helix=0.35); assign(pin,C); pin.parent=spin_root
shaft=cyl('shaft',0.06,2.6,loc=(0,0,1.45)); assign(shaft,S); shaft.parent=spin_root
uj=cyl('uj',0.11,0.2,loc=(0,0,0.9)); assign(uj,Y); uj.parent=spin_root
# steering wheel
bpy.ops.mesh.primitive_torus_add(major_radius=0.75,minor_radius=0.07,location=(0,0,2.75)); wr=smooth(bpy.context.object); assign(wr,BL); wr.parent=spin_root
for k in range(3):
    a=k*2*math.pi/3+math.pi/2
    sp=box('spoke',(0.72,0.12,0.05),loc=(0.36*math.cos(a),0.36*math.sin(a),2.75),rot=(0,0,a)); assign(sp,S); sp.parent=spin_root
hubw=cyl('hubw',0.2,0.14,loc=(0,0,2.75)); assign(hubw,Y); hubw.parent=spin_root
spin(spin_root,'Z',theta,step=2)
# rack
rack=E('rack')
rb=box('rackbar',(2.0,0.14,0.14),loc=(0,RP+0.07+0.04,0)); assign(rb,S); rb.parent=rack
for i in range(-14,15):
    t=box('tooth',(0.045,0.08,0.3),loc=(i*0.0628,RP+0.03,0)); assign(t,P); t.parent=rack
for sgn in (-1,1):
    bt=cyl('boot',0.13,0.35,loc=(sgn*1.15,RP+0.11,0),rot=(0,math.pi/2,0)); assign(bt,BL); bt.parent=rack
for f in range(1,301,2):
    rack.location.x=disp(f); rack.keyframe_insert('location',index=0,frame=f)
housing=cyl('housing',0.16,1.2,loc=(0,RP+0.11,0),rot=(0,math.pi/2,0)); assign(housing,C)
mtl=bpy.data.materials.new('glass'); mtl.use_nodes=True; b=mtl.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(0.6,0.9,1,1); b.inputs['Alpha'].default_value=0.25; b.inputs['Roughness'].default_value=0.1
housing.data.materials[0]=mtl
# wheels on kingpins + tie rods
for sgn in (-1,1):
    kp=E('kp',loc=(sgn*1.5,RP+0.11,0))
    for f in range(1,301,2):
        kp.rotation_euler[2]=yaw(f); kp.keyframe_insert('rotation_euler',index=2,frame=f)
    wl=E('wl',loc=(sgn*0.3,0.35,0),parent=kp)
    tire=cyl('tire',0.62,0.42,rot=(0,math.pi/2,0),verts=64); assign(tire,R); tire.parent=wl
    tire.modifiers['bev'].width=0.12; tire.modifiers['bev'].segments=4
    rim=cyl('rim',0.42,0.44,rot=(0,math.pi/2,0),verts=64); assign(rim,S); rim.parent=wl
    hb=cyl('hub',0.14,0.47,rot=(0,math.pi/2,0)); assign(hb,Y); hb.parent=wl
    arm=box('arm',(0.3,0.08,0.08),loc=(-sgn*0.05,0,0)); assign(arm,Y); arm.parent=kp
    tr=cyl('tierod',0.045,0.45,loc=(sgn*1.2,RP+0.11,0),rot=(0,math.pi/2,0)); assign(tr,Y); tr.parent=rack
    ball=cyl('ball',0.09,0.1,loc=(sgn*1.43,RP+0.11,0)); assign(ball,P); ball.parent=rack
bpy.ops.mesh.primitive_plane_add(size=30,location=(0,0,-0.63)); bpy.context.object.is_shadow_catcher=True
cam,tgt=camera((0.0,-6.6,3.6),(0.0,0.2,1.0),lens=36)
for f,loc in ((1,(1.0,-6.6,3.8)),(300,(-0.6,-6.8,3.2))):
    cam.location=loc; cam.keyframe_insert('location',frame=f)
