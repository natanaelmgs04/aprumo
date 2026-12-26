import bpy,os,math,sys
from mathutils import Vector
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S=os.environ.get('APRUMO_BLENDER',os.path.join(R,'.blender'))
def limpar():
    bpy.ops.wm.read_homefile(use_empty=True)
    import addon_utils; addon_utils.enable('bl_ext.user_default.mpfb')
def ativo(o):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
def aplicar(o,*mods):
    ativo(o)
    for m in (mods or [m.name for m in o.modifiers]): bpy.ops.object.modifier_apply(modifier=m)
def material(nome,cor,rug=.6,sheen=0.,spec=.5):
    m=bpy.data.materials.new(nome); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF'] if 'Principled BSDF' in m.node_tree.nodes else None
    if not b:
        nt=m.node_tree; nt.nodes.clear(); b=nt.nodes.new('ShaderNodeBsdfPrincipled'); o=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(b.outputs[0],o.inputs[0])
    b.inputs['Base Color'].default_value=(*cor,1); b.inputs['Roughness'].default_value=rug
    b.inputs['Sheen Weight'].default_value=sheen; b.inputs['Specular IOR Level'].default_value=spec
    return m
def render(nome,vistas,res=(420,900),amostras=24):
    """vistas: lista de (azimute graus, alvo xyz, altura de quadro m[, elevacao])"""
    sc=bpy.context.scene
    sc.render.engine='CYCLES'; sc.cycles.samples=amostras; sc.cycles.use_denoising=True; sc.cycles.max_bounces=4
    sc.render.resolution_x,sc.render.resolution_y=res; sc.view_settings.view_transform='AgX'
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True
    nt=w.node_tree; nt.nodes.clear(); bg=nt.nodes.new('ShaderNodeBackground'); o=nt.nodes.new('ShaderNodeOutputWorld'); nt.links.new(bg.outputs[0],o.inputs[0]); bg.inputs[0].default_value=(.8,.82,.85,1); bg.inputs[1].default_value=.55
    cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.lens=85; cam.data.sensor_fit='VERTICAL'; cam.data.sensor_height=36
    L=bpy.data.lights.new('k','AREA'); L.energy=160; L.size=1.6; k=bpy.data.objects.new('k',L); sc.collection.objects.link(k)
    arqs=[]
    for i,v in enumerate(vistas):
        az,alvo,h=v[:3]; el=math.radians(v[3] if len(v)>3 else 4); a=math.radians(az); t=Vector(alvo); d=h*85/36
        dirv=Vector((math.sin(a)*math.cos(el),-math.cos(a)*math.cos(el),math.sin(el)))
        cam.location=t+dirv*d; cam.rotation_euler=(-dirv).to_track_quat('-Z','Y').to_euler()
        a2=a-math.radians(55); k.location=t+Vector((math.sin(a2)*2.4,-math.cos(a2)*2.4,1.5)); k.rotation_euler=(t-k.location).to_track_quat('-Z','Y').to_euler()
        f=f'{S}/r_{nome}_{i}.png'; sc.render.filepath=f; bpy.ops.render.render(write_still=True); arqs.append(f)
    import numpy as np
    ims=[]
    for f in arqs:
        im=bpy.data.images.load(f); a=np.empty(len(im.pixels),dtype=np.float32); im.pixels.foreach_get(a); ims.append(a.reshape(im.size[1],im.size[0],4))
    f=np.concatenate(ims,axis=1); out=bpy.data.images.new('o',f.shape[1],f.shape[0]); out.pixels.foreach_set(f.ravel().copy()); out.filepath_raw=f'{S}/{nome}.png'; out.file_format='PNG'; out.save()
    for x in (cam,k): bpy.data.objects.remove(x)
def glb(o,arq):
    ativo(o); bpy.ops.export_scene.gltf(filepath=os.path.join(R,'public/modelos',arq),use_selection=True,export_format='GLB',export_apply=True,export_materials='EXPORT',export_vertex_color='ACTIVE',export_all_vertex_colors=False,export_yup=True)
