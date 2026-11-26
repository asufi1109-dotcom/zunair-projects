import sys,math,bpy; sys.path.insert(0,'/workspace/projects/0592bfac-e646-47e8-af07-49c8ff51afd7/cyc'); from lib import *
s=reset(samples=int(sys.argv[-1]) if sys.argv[-1].isdigit() else 24)
Y=mat('yel',(1.0,0.72,0.02),metal=0.6,rough=0.18,coat=0.6); P=mat('pink',(1.0,0.15,0.55),metal=0.5,rough=0.2,coat=0.6)
C=mat('cyan',(0.05,0.85,0.9),metal=0.5,rough=0.2,coat=0.6); G=mat('grn',(0.2,0.95,0.3),metal=0.5,rough=0.2,coat=0.6)
S=mat('steel',(0.8,0.82,0.85),metal=1,rough=0.15); R=mat('rub',(0.03,0.03,0.035),rough=0.55); RED=mat('red',(1,0.05,0.05),emit=2.0)
lights()
def E(name,loc=(0,0,0),rot=(0,0,0),parent=None):
    e=bpy.data.objects.new(name,None); bpy.context.collection.objects.link(e); e.location=loc; e.rotation_euler=rot; e.parent=parent; return e
FPS=30
def d_of(f):  # differential rate rev/s (0 straight, ramps in turn)
    t=f/FPS; x=min(max((t-4.0)/0.8,0),1); return 0.55*(x*x*(3-2*x))
wc=0.7
import functools
@functools.lru_cache(None)
def integ(f):
    return 0.0 if f<=0 else integ(f-1)+d_of(f)/FPS
for k in range(0,301,50): integ(k)
carrier_ang=lambda f: 2*math.pi*wc*f/FPS
dang=lambda f: 2*math.pi*integ(f)
# carrier (rotates about X)
car=E('carrier'); 
ax=E('caxis',parent=car)  
# carrier cage
for sx in (-1,1):
    pass
cage=cyl('cage',0.62,0.05,rot=(0,math.pi/2,0)); cage.location=(0.55,0,0); assign(cage,S); cage.parent=car
for z in (0.4,-0.4):
    pin=cyl('pin',0.05,0.9,loc=(0,0,0)); assign(pin,S); pin.parent=car
ring=gear('ring',48,0.78,0.12,hole=0.5,helix=0.25); assign(ring,Y); re=E('re',loc=(0.62,0,0),rot=(0,math.pi/2,0),parent=car); ring.parent=re
# spider gears on carrier, axis along Z (radial)
for i,z in enumerate((0.38,-0.38)):
    hold=E('sp%d'%i,loc=(0,0,z),rot=(0, 0 if z>0 else math.pi,0),parent=car)
    sg=gear('spider',12,0.2,0.12,helix=0); assign(sg,G if i==0 else C); sg.parent=hold
    spin(sg,'Z',lambda f,i=i: dang(f)*(0.3/0.2)*(1 if i==0 else -1),step=2)
car_frames=lambda f: carrier_ang(f)
spin(car,'X',car_frames,step=2)
# side gears + axles + wheels
for side,sgn in (('L',-1),('R',1)):
    h=E('h'+side)
    ang=lambda f,sgn=sgn: carrier_ang(f)+sgn*dang(f)
    spin(h,'X',ang,step=2)
    ge=E('ge'+side,loc=(sgn*0.3,0,0),rot=(0,math.pi/2,0),parent=h); g=gear('side',18,0.3,0.12,hole=0.06); assign(g,P); g.parent=ge
    a=cyl('axle'+side,0.06,1.0,loc=(sgn*0.8,0,0),rot=(0,math.pi/2,0)); assign(a,S); a.parent=h
    tire=cyl('tire'+side,0.62,0.42,loc=(sgn*1.4,0,0),rot=(0,math.pi/2,0),verts=64); assign(tire,R); tire.parent=h
    tire.modifiers['bev'].width=0.12; tire.modifiers['bev'].segments=4
    rim=cyl('rim'+side,0.42,0.44,loc=(sgn*1.4,0,0),rot=(0,math.pi/2,0),verts=64); assign(rim,S); rim.parent=h
    hub=cyl('hub'+side,0.14,0.47,loc=(sgn*1.4,0,0),rot=(0,math.pi/2,0)); assign(hub,Y); hub.parent=h
    mk=box('mark'+side,(0.44,0.12,0.06),loc=(sgn*1.4,0,0.6)); assign(mk,RED); mk.parent=h
    for k in range(5):
        sp=box('spk',(0.43,0.07,0.36),loc=(sgn*1.4,0.2*math.cos(k*1.2566),0.2*math.sin(k*1.2566)),rot=(k*1.2566,0,0)); assign(sp,S); sp.parent=h
# pinion from driveshaft along Y, meshing ring gear
pe=E('pe',loc=(0.62-0.2,-0.95,0),rot=(math.pi/2,0,0)); pin=gear('pinion',12,0.2,0.3,helix=0.4); assign(pin,C); pin.parent=pe
spin(pin,'Z',lambda f: -carrier_ang(f)*48/12,step=2)
ds=cyl('drive',0.07,1.6,loc=(0.42,-1.9,0),rot=(math.pi/2,0,0)); assign(ds,S)
spin(ds,'Y',lambda f: carrier_ang(f)*4,step=2)
# shadow floor
bpy.ops.mesh.primitive_plane_add(size=30,location=(0,0,-0.63)); fl=bpy.context.object; fl.is_shadow_catcher=True
s.render.film_transparent=False
cam,tgt=camera((1.5,-6.0,3.4),(0.15,-0.2,0.05),lens=44)
# slow drift
for f,(x,y,z) in ((1,(1.8,-6.0,3.6)),(300,(0.6,-6.3,2.8))):
    cam.location=(x,y,z); cam.keyframe_insert('location',frame=f)
s.render.image_settings.file_format='PNG'
