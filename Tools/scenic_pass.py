"""Refine roof silhouettes and replace overlapping path primitives with editable curves."""
import unreal as u
import math as m, random 
V=u.Vector
A=u.get_editor_subsystem(u.EditorActorSubsystem);L=u.get_editor_subsystem(u.LevelEditorSubsystem)
E=u.EditorAssetLibrary
ROOT='/Game/RememberMia'
MAP=ROOT+'/Maps/L_RememberMia'
assert L.load_level(MAP)
def asset(tag,name):return E.load_asset(ROOT+'/'+tag+'/'+name)
R=random.Random(938)
def path(points,spacing=15):
    pts=[points[0]]+list(points)+[points[-1]]
    out=[]
    for i in range(1,len(pts)-2):
        a,b,c,d=pts[i-1:i+3];n=max(2,int(m.dist(b,c)/spacing))
        for j in range(n):
            t=j/n;out.append(tuple(.5*(2*b[k]+(-a[k]+c[k])*t+(2*a[k]-5*b[k]+4*c[k]-d[k])*t*t+(-a[k]+3*b[k]-3*c[k]+d[k])*t*t*t) for k in (0,1)))
    return out+[points[-1]]
def ribbon(name,folder,coords,width,skin,z,phase):
    material=asset('Materials','M_'+skin)
    dest=ROOT+'/Meshes/SM_'+name
    if not E.does_asset_exist(dest):
        points=path(coords); verts=[]; norms=[]; idx=[]; uv=[]; travel=0
        for i,(x,y) in enumerate(points):
            if i: travel+=m.dist(points[i],points[i-1])
            a=points[max(0,i-1)];b=points[min(len(points)-1,i+1)]
            th=m.atan2(b[1]-a[1],b[0]-a[0]); wav=4*m.sin(travel*.051+phase)+8*m.sin(travel*.022+phase)+10*m.sin(travel*.009+phase)
            f=1 if i not in (0,len(points)-1) else .97
            for j in range(5):
                p=j*.5-1
                r=p*(width*.5+wav)*f
                verts.append(V(x-m.sin(th)*r,y+m.cos(th)*r,z+(1-p*p)*1.6))
                norms.append(V(0,0,1)); uv.append(u.Vector2D(x/265,y/265))
        for i in range(len(points)-1):
            o=i*5
            for j in range(4):
                a=o+j;b=a+1;c=a+5;d=c+1
                idx.extend([u.IntVector(a,b,c),u.IntVector(b,d,c)])
        buff=u.GeometryScriptSimpleMeshBuffers()
        buff.set_editor_property('vertices',verts);buff.set_editor_property('triangles',idx)
        buff.set_editor_property('normals',norms);buff.set_editor_property('uv0',uv)
        dyn=u.DynamicMesh()
        u.GeometryScript_MeshEdits.append_buffers_to_mesh(dyn,buff)
        opts=u.GeometryScriptCreateNewStaticMeshAssetOptions()
        try: opts.set_editor_property('enable_recompute_normals',False)
        except Exception: pass
        sm,_=u.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dyn,dest,opts)
        assert sm,'ribbon asset '+name
        E.save_loaded_asset(sm,False)
    else: sm=E.load_asset(dest)
    a=A.spawn_actor_from_class(u.StaticMeshActor,V(0,0,0))
    a.set_actor_label(name);a.set_folder_path(folder)
    mc=a.get_component_by_class(u.StaticMeshComponent); mc.set_static_mesh(sm);mc.set_material(0,material)
    mc.set_collision_profile_name('NoCollision');mc.set_cast_shadow(False)
    return a
ribbons=[
 ('Village_laneway','02 Village/Lanes',[(-7400,-520),(-6100,-100),(-4850,110),(-3670,-50),(-2770,-120)],455,'EarthLight',3.3,1),
 ('Forest_main_trail','03 Forest/Trails',[(-2800,-120),(-2180,-520),(-1500,-890),(-750,-670),(-70,-50),(520,580),(1200,650),(1780,120),(2240,0),(2400,0)],325,'Earth',3.5,2),
 ('Forest_loop','03 Forest/Trails',[(-1650,-810),(-1000,-1460),(-120,-1480),(670,-890),(1130,190)],198,'Litter',3.7,3),
 ('Clearing_trail','05 Clearing/Arrival',[(6350,0),(6790,0),(7200,140),(7710,130),(8080,20)],285,'EarthLight',3.6,4)]
existing=A.get_all_level_actors()
for args in ribbons:
    if not any(a.get_actor_label()==args[0] for a in existing): ribbon(*args)
for a in existing:
    folder=str(a.get_folder_path()); label=a.get_actor_label()
    if (folder in ('02 Village/Lanes','03 Forest/Trails','05 Clearing/Arrival') and label.startswith(('Cube','Sphere'))) or (folder=='04 Hedge Maze/Walkways' and label.startswith('Sphere')):
        A.destroy_actor(a)
    if folder.startswith('02 Village/Cottages/') and label=='Cube Clay':
        r=a.get_actor_rotation();a.set_actor_rotation(u.Rotator(pitch=-r.pitch,yaw=r.yaw,roll=r.roll),False)
    if isinstance(a,u.DirectionalLight):
        a.set_actor_rotation(u.Rotator(pitch=-10,yaw=151,roll=0),False)
    if isinstance(a,u.SkyLight):
        a.get_component_by_class(u.SkyLightComponent).set_intensity(1.12)
ue=u.get_editor_subsystem(u.UnrealEditorSubsystem)
ue.set_level_viewport_camera_info(V(-6810,-330,176),u.Rotator(pitch=-1,yaw=17,roll=0))
assert L.save_current_level()
u.log('MIA_SCENIC_SAVED four trails and roof pitch checked')
