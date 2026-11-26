import bpy, bmesh, math
from mathutils import Vector
def reset(res=(432,768), samples=10, frames=300, fps=30):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.device='CPU'
    s.cycles.samples=samples; s.cycles.use_denoising=False; s.cycles.use_adaptive_sampling=True; s.cycles.adaptive_threshold=0.05
    s.cycles.max_bounces=3; s.render.use_persistent_data=True; s.cycles.glossy_bounces=2; s.cycles.transmission_bounces=2; s.cycles.diffuse_bounces=2
    s.render.resolution_x,s.render.resolution_y=res; s.render.fps=fps; s.frame_start=1; s.frame_end=frames
    s.view_settings.view_transform='Standard'
    w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; nt=w.node_tree
    bg=nt.nodes['Background']; tc=nt.nodes.new('ShaderNodeTexCoord'); sep=nt.nodes.new('ShaderNodeSeparateXYZ'); ramp=nt.nodes.new('ShaderNodeValToRGB')
    nt.links.new(tc.outputs['Window'],sep.inputs[0]); nt.links.new(sep.outputs['Y'],ramp.inputs[0]); nt.links.new(ramp.outputs[0],bg.inputs[0])
    ramp.color_ramp.elements[0].color=(0.05,0.30,0.95,1); ramp.color_ramp.elements[1].color=(0.45,0.78,1.0,1)
    bg.inputs[1].default_value=1.0
    # light path trick: reflections see a soft studio
    lp=nt.nodes.new('ShaderNodeLightPath'); mix=nt.nodes.new('ShaderNodeMixShader'); b2=nt.nodes.new('ShaderNodeBackground'); b2.inputs[0].default_value=(1,1,1,1); b2.inputs[1].default_value=0.8
    out=nt.nodes['World Output']; nt.links.new(lp.outputs['Is Camera Ray'],mix.inputs[0]); nt.links.new(b2.outputs[0],mix.inputs[1]); nt.links.new(bg.outputs[0],mix.inputs[2]); nt.links.new(mix.outputs[0],out.inputs[0])
    return s
def mat(name,col,metal=0.0,rough=0.3,emit=0.0,coat=0.0):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Metallic'].default_value=metal; b.inputs['Roughness'].default_value=rough
    b.inputs['Coat Weight'].default_value=coat
    if emit: b.inputs['Emission Color'].default_value=(*col,1); b.inputs['Emission Strength'].default_value=emit
    return m
def assign(o,m):
    o.data.materials.clear(); o.data.materials.append(m); return o
def smooth(o,angle=35):
    for p in o.data.polygons: p.use_smooth=True
    o.modifiers.new('bev','BEVEL').width=0.01; o.modifiers['bev'].segments=2; o.modifiers['bev'].limit_method='ANGLE'
    try: o.data.set_sharp_from_angle(angle=math.radians(angle))
    except Exception: pass
    return o
def gear(name,teeth,r,width,hole=0.0,tooth_h=None,helix=0.0):
    th=tooth_h or r*0.12; bm=bmesh.new(); pts=[]
    n=teeth*4
    for i in range(n):
        a=2*math.pi*i/n; k=i%4; rr=r+th/2 if k in (1,2) else r-th/2
        a+= (math.pi/teeth)*0.15*(1 if k==1 else -1 if k==2 else 0)
        pts.append((rr*math.cos(a),rr*math.sin(a)))
    def ring(z,rot):
        return [bm.verts.new((x*math.cos(rot)-y*math.sin(rot),x*math.sin(rot)+y*math.cos(rot),z)) for x,y in pts]
    a=ring(-width/2,-helix/2); b=ring(width/2,helix/2)
    for i in range(n):
        j=(i+1)%n; bm.faces.new((a[i],a[j],b[j],b[i]))
    if hole>0:
        ha=[bm.verts.new((hole*math.cos(2*math.pi*i/n),hole*math.sin(2*math.pi*i/n),-width/2)) for i in range(n)]
        hb=[bm.verts.new((hole*math.cos(2*math.pi*i/n),hole*math.sin(2*math.pi*i/n),width/2)) for i in range(n)]
        for i in range(n):
            j=(i+1)%n; bm.faces.new((ha[j],ha[i],hb[i],hb[j])); bm.faces.new((a[i],a[j],ha[j],ha[i])); bm.faces.new((b[j],b[i],hb[i],hb[j]))
    else:
        bm.faces.new(a[::-1]); bm.faces.new(b)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o)
    return smooth(o)
def cyl(name,r,depth,loc=(0,0,0),rot=(0,0,0),verts=48):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=depth,location=loc,rotation=rot,vertices=verts); o=bpy.context.object; o.name=name; return smooth(o)
def box(name,size,loc=(0,0,0),rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(location=loc,rotation=rot); o=bpy.context.object; o.name=name; o.scale=[x/2 for x in size]; bpy.ops.object.transform_apply(scale=True); return smooth(o)
def camera(loc,target,lens=50):
    bpy.ops.object.camera_add(location=loc); c=bpy.context.object; c.data.lens=lens
    e=bpy.data.objects.new('tgt',None); bpy.context.collection.objects.link(e); e.location=target
    t=c.constraints.new('TRACK_TO'); t.target=e; t.track_axis='TRACK_NEGATIVE_Z'; t.up_axis='UP_Y'
    bpy.context.scene.camera=c; return c,e
def lights():
    for loc,en,sz,col in [((4,-4,6),900,4,(1,0.97,0.92)),((-5,-2,3),400,5,(0.85,0.9,1)),((0,5,5),600,3,(1,1,1))]:
        bpy.ops.object.light_add(type='AREA',location=loc); l=bpy.context.object; l.data.energy=en; l.data.size=sz; l.data.color=col
        t=l.constraints.new('TRACK_TO'); e=bpy.data.objects.new('lt',None); bpy.context.collection.objects.link(e); t.target=e; t.track_axis='TRACK_NEGATIVE_Z'
def spin(o,axis,func,start=1,end=300,step=1):
    idx='XYZ'.index(axis)
    for f in range(start,end+1,step):
        o.rotation_euler[idx]=func(f); o.keyframe_insert('rotation_euler',index=idx,frame=f)
    for fc in o.animation_data.action.fcurves:
        for k in fc.keyframe_points: k.interpolation='LINEAR'
