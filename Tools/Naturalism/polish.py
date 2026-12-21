"""Final surface and vegetation polish on the revised level only."""
import unreal as u, os, random, math as m
E=u.EditorAssetLibrary
M=u.MaterialEditingLibrary
A=u.get_editor_subsystem(u.EditorActorSubsystem)
L=u.get_editor_subsystem(u.LevelEditorSubsystem)
BASE='/Game/RememberMia'
ROOT=BASE+'/Naturalism'
MP=u.MaterialProperty
V=u.Vector
R=random.Random(582)
def load(p):
    o=E.load_asset(p)
    assert o,p
    return o
def node(a,cl,**kw):
    o=M.create_material_expression(a,getattr(u,'MaterialExpression'+cl))
    for k,j in kw.items():o.set_editor_property(k,j)
    return o
def link(a,k,b,j): assert M.connect_material_expressions(a,k,b,j),(str(a),k,str(b),j)
def vcolor(x):return u.LinearColor(*x,1)
def surface(n,key,meters,tint):
    mat=load(ROOT+'/Materials/M_'+n)
    M.delete_all_material_expressions(mat)
    w=node(mat,'WorldPosition')
    info=u.CustomInput();info.set_editor_property('input_name','World')
    uv=node(mat,'Custom',description='Planar UV in world centimeters',code='return (float2)World.xy / %.1f;'%meters,output_type=u.CustomMaterialOutputType.CMOT_FLOAT2,inputs=[info])
    if not M.connect_material_expressions(w,'XYZ',uv,'World'):link(w,'',uv,'World')
    get_tex=lambda suffix:load(ROOT+'/Textures/T_'+key+'_'+suffix)
    d=node(mat,'TextureSample',texture=get_tex('Color'))
    nm=node(mat,'TextureSample',texture=get_tex('Normal'),sampler_type=u.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    r=node(mat,'TextureSample',texture=get_tex('Rough'),sampler_type=u.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    for s in (d,nm,r):link(uv,'',s,'UVs')
    mix=node(mat,'Multiply')
    tk=node(mat,'Constant3Vector',constant=vcolor(tint))
    link(d,'RGB',mix,'A');link(tk,'',mix,'B')
    assert M.connect_material_property(mix,'',MP.MP_BASE_COLOR)
    assert M.connect_material_property(nm,'RGB',MP.MP_NORMAL)
    assert M.connect_material_property(r,'R',MP.MP_ROUGHNESS)
    M.recompile_material(mat);assert E.save_loaded_asset(mat,False)
    return mat
assert L.load_level(BASE+'/Maps/L_RememberMia_Natur')
all_actors=A.get_all_level_actors()
assert len(all_actors)>350
assert not any(str(a.get_folder_path())=='08 Naturalism/Village/Meadow banks' for a in all_actors)
field=surface('Meadow','leafy_grass',180,(1.02,1.05,.72))
lane=surface('Lane','stony_dirt_path',172,(1.03,.86,.69))
trail=surface('Trail','stony_dirt_path',137,(.84,.77,.64))
for a in all_actors:
    f=str(a.get_folder_path())
    for c in a.get_components_by_class(u.StaticMeshComponent):
        mt=c.get_material(0); sm=c.get_editor_property('static_mesh')
        if not mt or not sm:continue
        if mt.get_name() in ('M_Earth','M_EarthLight','M_Litter','M_Ruts'):
            c.set_material(0,lane if f.startswith('02 Village/Lanes') else trail)
        if '/Canopy' in f and sm.get_name().startswith(('SM_Leaves_broad','SM_Leaves_pine')):
            sf=1.23 if sm.get_name().endswith('broad') else 1.14
            if isinstance(c,u.InstancedStaticMeshComponent):
                for i in range(c.get_instance_count()):
                    t=c.get_instance_transform(i,False)
                    if isinstance(t,tuple): t=t[-1]
                    if t is None:continue
                    sc=t.scale3d
                    t.scale3d=V(sc.x*sf,sc.y*sf,sc.z*1.10)
                    c.update_instance_transform(i,t,False,False,False)
                c.set_cull_distances(8000,12600)
            else:
                sc=a.get_actor_scale3d(); a.set_actor_scale3d(V(sc.x*sf,sc.y*sf,sc.z*1.1))
grasspaths=E.list_assets(ROOT+'/Plants/grass_medium_01',True,False)
grasses=[load(p) for p in grasspaths if any('StaticMeshes/grass_medium_01_'+n in p for n in ('mid_a','large_a','large_c','small_a'))]
cls=load(BASE+'/Blueprints/BP_ScatterCluster').generated_class()
for sm in grasses:
    b=sm.get_bounding_box();a1=b.get_editor_property('min');a2=b.get_editor_property('max')
    span=max(a2.x-a1.x,a2.y-a1.y)
    arr=[]
    # Deliberately clustered rather than uniformly scattered. The centre of the lane and door approaches stay clear.
    for cx,cy,r in [(-7120,-39,230),(-6990,-720,180),(-6600,247,168),(-5900,-523,120),(-5670,390,128),(-5120,-362,182),(-4590,486,160),(-3920,-510,120),(-3490,510,200),(-3230,-480,200),(-2760,374,160)]:
        for i in range(19):
            th=R.random()*m.tau;rho=r*R.random()**.5
            px=cx+m.cos(th)*rho;py=cy+m.sin(th)*rho
            if abs(py-(-140+(px+6100)*.15 if px<-4850 else 0))<215:continue
            s=R.uniform(23,65)/span
            yaw=R.random()*m.tau
            x=(a2.x+a1.x)*s*.5;y=(a2.y+a1.y)*s*.5
            arr.append(u.Transform(location=V(px-x*m.cos(yaw)+y*m.sin(yaw),py-x*m.sin(yaw)-y*m.cos(yaw),-a1.z*s-.6),rotation=u.Rotator(yaw=m.degrees(yaw)),scale=V(s,s,s)))
    a=A.spawn_actor_from_class(cls,V(0,0,0))
    a.set_actor_label('Native meadow banks / '+sm.get_name())
    a.set_folder_path('08 Naturalism/Village/Meadow banks')
    c=a.get_component_by_class(u.InstancedStaticMeshComponent)
    c.set_static_mesh(sm);c.set_collision_profile_name('NoCollision');c.set_cull_distances(3900,6000)
    c.add_instances(arr,False,True,False)
# Save instance usage on assets owned by this revision.
for a in A.get_all_level_actors():
    for c in a.get_components_by_class(u.InstancedStaticMeshComponent):
        sm=c.get_editor_property('static_mesh')
        if sm:
            for i in range(c.get_num_materials()):
                mt=c.get_material(i)
                if isinstance(mt,u.Material) and mt.get_path_name().startswith(ROOT):
                    try:
                        M.set_material_usage(mt,u.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
                        E.save_loaded_asset(mt,True)
                    except Exception:pass
assert L.save_current_level()
u.log('NATURE_POLISH_SAVED')

