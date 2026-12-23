import os, sys, fcntl, time
os.environ.setdefault("KITCHEN_OUT","/tmp/claude-0/s/586347289971/scratchpad/loaders/out")
from kit import *
LOCK="/tmp/claude-0/s/586347289971/scratchpad/render.lock"
PN=np.load("/tmp/claude-0/s/586347289971/scratchpad/loaders/paint.npz")
class Turn:
    """same lock as flock(1); hands the machine back after 60 s of rendering"""
    def __init__(s): s.f=open(LOCK,"a"); s.t=None; s.last=20
    def __enter__(s):
        if s.t and time.time()-s.t+s.last>58: s.release(); time.sleep(1.5)
        if not s.t: fcntl.flock(s.f,fcntl.LOCK_EX); s.t=time.time()
        s.a=time.time()
    def __exit__(s,*a): s.last=time.time()-s.a; print("render %.0fs"%s.last,flush=True)
    def release(s):
        if s.t: fcntl.flock(s.f,fcntl.LOCK_UN); s.t=None
TURN=Turn()
def engine(w,h,spp,view="Standard",expo=0,thr=.03):
    s=bpy.context.scene; c=s.cycles; s.render.engine="CYCLES"; c.device="CPU"; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=thr
    c.use_denoising=True; c.max_bounces=6; c.sample_clamp_indirect=5; s.render.film_transparent=True; s.render.threads_mode="FIXED"; s.render.threads=4
    s.render.resolution_x,s.render.resolution_y=w,h; s.view_settings.view_transform=view; s.view_settings.exposure=expo
    s.render.image_settings.file_format="PNG"; s.render.image_settings.color_mode="RGBA"; s.render.image_settings.color_depth="8"
def render(name):
    s=bpy.context.scene; s.render.filepath=f"{OUT}/{name}.png"
    with TURN: bpy.ops.render.render(write_still=True)
def studio(diffuse,strength,axis,stops,gl=1.0):
    """world: soft dome for diffuse light, striped softboxes for reflections"""
    s=bpy.context.scene; w=bpy.data.worlds.new("w"); s.world=w; w.use_nodes=True; n,l=w.node_tree.nodes,w.node_tree.links; n.clear()
    g=n.new("ShaderNodeTexCoord"); d=n.new("ShaderNodeVectorMath"); d.operation="DOT_PRODUCT"; d.inputs[1].default_value=axis
    m=n.new("ShaderNodeMapRange"); m.inputs["From Min"].default_value=-1; r=n.new("ShaderNodeValToRGB"); e=r.color_ramp.elements
    while len(e)<len(stops): e.new(.5)
    for q,(p,c) in zip(e,stops): q.position=p; q.color=(*(c if isinstance(c,tuple) else (c,)*3),1)
    b1=n.new("ShaderNodeBackground"); b1.inputs[0].default_value=(*diffuse,1); b1.inputs[1].default_value=strength
    b2=n.new("ShaderNodeBackground"); b2.inputs[1].default_value=gl
    lp=n.new("ShaderNodeLightPath"); mx=n.new("ShaderNodeMixShader"); o=n.new("ShaderNodeOutputWorld")
    l.new(g.outputs["Generated"],d.inputs[0]); l.new(d.outputs["Value"],m.inputs[0]); l.new(m.outputs[0],r.inputs[0]); l.new(r.outputs[0],b2.inputs[0])
    l.new(lp.outputs["Is Glossy Ray"],mx.inputs[0]); l.new(b1.outputs[0],mx.inputs[1]); l.new(b2.outputs[0],mx.inputs[2]); l.new(mx.outputs[0],o.inputs[0])
def area(loc,target,size,e,c=(1,.95,.88),glossy=True):
    d=bpy.data.lights.new("a","AREA"); d.shape="RECTANGLE"; d.size,d.size_y=size; d.energy=e; d.color=c; o=bpy.data.objects.new("a",d); bpy.context.scene.collection.objects.link(o)
    o.location=loc; o.rotation_euler=(Vector(loc)-Vector(target)).to_track_quat("Z","Y").to_euler(); o.visible_glossy=glossy; return o
def steel(rough=.13,scr=.05,axis=(1,40,40),color=(.80,.81,.83)):
    m=mat(color,rough=rough,sss=0,spec=.5); n,l=m.node_tree.nodes,m.node_tree.links; p=n["Principled BSDF"]; p.inputs["Metallic"].default_value=1
    c=n.new("ShaderNodeTexCoord"); mp=n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=axis; t=n.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value=6; t.inputs["Detail"].default_value=6
    b=n.new("ShaderNodeBump"); b.inputs["Strength"].default_value=scr; b.inputs["Distance"].default_value=.01
    l.new(c.outputs["Object"],mp.inputs[0]); l.new(mp.outputs[0],t.inputs["Vector"]); l.new(t.outputs[0],b.inputs["Height"]); l.new(b.outputs[0],p.inputs["Normal"])
    q=n.new("ShaderNodeMapRange"); q.inputs["To Min"].default_value=rough*.7; q.inputs["To Max"].default_value=rough*1.5; l.new(t.outputs[0],q.inputs[0]); l.new(q.outputs[0],p.inputs["Roughness"]); return m
def wood(scale=1.,dark="#5e2f14",light="#b97538"):
    """long grain along object X"""
    m=mat(light,rough=.42,sss=0,coat=.35,spec=.5); n,l=m.node_tree.nodes,m.node_tree.links; p=n["Principled BSDF"]; p.inputs["Coat Roughness"].default_value=.22
    c=n.new("ShaderNodeTexCoord"); mp=n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(.55*scale,5*scale,5*scale); l.new(c.outputs["Object"],mp.inputs[0])
    a=n.new("ShaderNodeTexNoise"); a.inputs["Scale"].default_value=1.3; a.inputs["Detail"].default_value=8; a.inputs["Distortion"].default_value=.8
    m2=n.new("ShaderNodeMapping"); m2.inputs["Scale"].default_value=(1.5*scale,46*scale,46*scale); l.new(c.outputs["Object"],m2.inputs[0]); f=n.new("ShaderNodeTexNoise"); f.inputs["Scale"].default_value=1; f.inputs["Detail"].default_value=4
    l.new(mp.outputs[0],a.inputs["Vector"]); l.new(m2.outputs[0],f.inputs["Vector"])
    x=n.new("ShaderNodeMath"); x.operation="MULTIPLY_ADD"; x.inputs[1].default_value=.55; l.new(f.outputs[0],x.inputs[0]); l.new(a.outputs[0],x.inputs[2])
    r=n.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position=.52; r.color_ramp.elements[0].color=(*lin(dark),1); r.color_ramp.elements[1].position=1.0; r.color_ramp.elements[1].color=(*lin(light),1)
    l.new(x.outputs[0],r.inputs[0]); l.new(r.outputs[0],p.inputs["Base Color"])
    b=n.new("ShaderNodeBump"); b.inputs["Strength"].default_value=.12; b.inputs["Distance"].default_value=.01; l.new(f.outputs[0],b.inputs["Height"]); l.new(b.outputs[0],p.inputs["Normal"]); return m
def butter(c="#f8f3e8",bump=.12,scatter=.035,attr=None,sss=.8,size=1.):
    m=mat(c,rough=.42,sss=sss,scale=scatter,spec=.42,attr=attr); n,l=m.node_tree.nodes,m.node_tree.links; p=n["Principled BSDF"]
    co=n.new("ShaderNodeTexCoord"); a=n.new("ShaderNodeTexNoise"); a.inputs["Scale"].default_value=34*size; a.inputs["Detail"].default_value=6; a.inputs["Roughness"].default_value=.6
    b=n.new("ShaderNodeBump"); b.inputs["Strength"].default_value=bump; b.inputs["Distance"].default_value=.02/size
    q=n.new("ShaderNodeMapRange"); q.inputs["To Min"].default_value=.32; q.inputs["To Max"].default_value=.55
    l.new(co.outputs["Object"],a.inputs["Vector"]); l.new(a.outputs[0],b.inputs["Height"]); l.new(b.outputs[0],p.inputs["Normal"]); l.new(a.outputs[0],q.inputs[0]); l.new(q.outputs[0],p.inputs["Roughness"]); return m
def grid(name,P,m,colors=None,wrap=False,flip=False):
    h,w=P.shape[:2]; i=np.arange(h*w).reshape(h,w)
    if wrap: i=np.c_[i,i[:,:1]]
    f=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)
    return mesh(name,P.reshape(-1,3),f[:,::-1] if flip else f,m,colors=None if colors is None else colors.reshape(-1,3))
def catcher(z=0,size=60):
    bpy.ops.mesh.primitive_plane_add(size=size,location=(0,0,z)); o=bpy.context.object; o.is_shadow_catcher=True; return o
