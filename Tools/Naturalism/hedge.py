"""Close up the hedge foliage and match the clearing to the new woodland."""
import unreal as u,os,math as m,random
V=u.Vector
E=u.EditorAssetLibrary
A=u.get_editor_subsystem(u.EditorActorSubsystem)
L=u.get_editor_subsystem(u.LevelEditorSubsystem)
BASE='/Game/RememberMia'
ROOT=BASE+'/Naturalism'
def load(p):
    o=E.load_asset(p)
    assert o,p
    return o
def opt(o,k,v):
    try:o.set_editor_property(k,v)
    except Exception as e:u.log_warning('NATURE_OPTION '+k+': '+str(e))
assert L.load_level(BASE+'/Maps/L_RememberMia_Natur')
a0=A.get_all_level_actors()
assert not any(str(a.get_folder_path())=='08 Naturalism/Maze/Hedge face' for a in a0)
def mesh(k):
    path=ROOT+'/Meshes/SM_HedgeSide_'+str(k)
    if E.does_asset_exist(path):return load(path)
    rnd=random.Random(222+k)
    verts=[];uv=[];ts=[];colors=[]
    for side in (-1,1):
        for i in range(1190):
            x=rnd.uniform(-216,216)
            z=rnd.uniform(-82,91)
            fac=m.sin(x*.034+z*.051)*m.cos(z*.076)
            y=side*(60+fac*7+rnd.uniform(1,15) + 2.3*m.sin(z*.11))
            th=rnd.uniform(0,m.tau);dx=m.cos(th);dz=m.sin(th)
            length=rnd.uniform(3.1,10.8); width=length*rnd.uniform(.33,.56)
            j=len(verts)
            for s,t,r in [(-1,0,0),(-.28,-1,-1),(.56,-.56,.12),(1,0,.4),(.45,.7,.25),(-.32,1,-.82),(0,0,1.3)]:
                verts.append(V(x+dx*s*length-dz*t*width,y+side*r*width*.4,z+dz*s*length+dx*t*width))
                uv.append(u.Vector2D((s+1)*.5,(t+1)*.5))
            ts.extend(u.IntVector(j+n,j+(n+1)%6,j+6) for n in range(6))
            shade=rnd.uniform(.55,1.3)*(.64+.36*(z+89)/180)
            pal=rnd.choice([(.071,.17,.025),(.048,.119,.021),(.094,.17,.028),(.127,.2,.043),(.092,.16,.03)])
            colors.extend(u.LinearColor(*(q*shade*s for q in pal),1) for s in (.69,.78,.96,1.2,1.02,.82,1.13))
    # Finish the narrow ends of unconnected hedge segments as well.
    for side in (-1,1):
        for i in range(210):
            x=side*rnd.uniform(213,226);y=rnd.uniform(-61,61);z=rnd.uniform(-84,90)
            s=rnd.uniform(2.1,7.4);j=len(verts)
            for ax,ay,az in ((0,-1,0),(-.4,0,-1),(.08,1,0),(.46,0,.85)):
                verts.append(V(x+ax*s,y+ay*s,z+az*s));uv.append(u.Vector2D((ay+1)*.5,(az+1)*.5))
            ts.extend([u.IntVector(j,j+1,j+2),u.IntVector(j,j+2,j+3)])
            fac=rnd.uniform(.72,1.25)
            colors.extend([u.LinearColor(.073*fac,.139*fac,.031*fac,1)]*4)
    b=u.GeometryScriptSimpleMeshBuffers()
    for key,v in [('vertices',verts),('triangles',ts),('uv0',uv),('vertex_colors',colors)]:b.set_editor_property(key,v)
    dyn=u.DynamicMesh();u.GeometryScript_MeshEdits.append_buffers_to_mesh(dyn,b)
    sm,_=u.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dyn,path,u.GeometryScriptCreateNewStaticMeshAssetOptions())
    assert sm and E.save_loaded_asset(sm,False)
    return sm
broad=load(ROOT+'/Meshes/SM_Leaves_broad'); shrub=load(ROOT+'/Meshes/SM_Leaves_hedge')
bmat=load(ROOT+'/Materials/M_Foliage_broad'); hmat=load(ROOT+'/Materials/M_Foliage_hedge')
meadow=load(ROOT+'/Materials/M_Meadow')
xfs=[]
for a in a0:
    f=str(a.get_folder_path())
    for c in a.get_components_by_class(u.StaticMeshComponent):
        sm=c.get_editor_property('static_mesh'); mat=c.get_material(0)
        if not sm or not mat:continue
        model=sm.get_name()
        if f=='04 Hedge Maze/Hedges' and mat.get_name()=='M_HedgeInterior':
            assert isinstance(c,u.InstancedStaticMeshComponent)
            for i in range(c.get_instance_count()):
                t=c.get_instance_transform(i,True)
                if isinstance(t,tuple):t=t[-1]
                t.scale3d=V(1,1,1); xfs.append(t)
        if f.startswith('05 Clearing') and model=='SM_FoliageCluster':
            c.set_static_mesh(broad);c.set_material(0,bmat)
        if (f.startswith('05 Clearing') or f.startswith('03 Forest/Ground cover')) and model=='SM_ShrubCluster':
            c.set_static_mesh(shrub);c.set_material(0,hmat)
        if f=='05 Clearing/Wooded ridge' and model=='Sphere':
            c.set_material(0,meadow)
    if isinstance(a,u.SkyLight):
        c=a.get_component_by_class(u.SkyLightComponent)
        c.set_intensity(1.48)
        opt(c,'lower_hemisphere_is_solid_color',False)
    if isinstance(a,u.DirectionalLight):
        c=a.get_component_by_class(u.DirectionalLightComponent)
        opt(c,'shadow_amount',.86)
    if isinstance(a,u.PostProcessVolume):
        s=a.get_editor_property('settings')
        opt(s,'override_color_gamma',True)
        opt(s,'color_gamma',u.Vector4(1.09,1.08,1.06,1))
        opt(s,'override_auto_exposure_bias',True)
        opt(s,'auto_exposure_bias',.18)
        a.set_editor_property('settings',s)
assert len(xfs)>75
cls=load(BASE+'/Blueprints/BP_ScatterCluster').generated_class()
for k in range(3):
    a=A.spawn_actor_from_class(cls,V(0,0,0))
    a.set_actor_label('Face foliage %d'%(k+1));a.set_folder_path('08 Naturalism/Maze/Hedge face')
    c=a.get_component_by_class(u.InstancedStaticMeshComponent)
    c.set_static_mesh(mesh(k));c.set_material(0,hmat);c.set_collision_profile_name('NoCollision')
    c.set_cull_distances(3500,5100)
    # The core and canopy already cast the major shadow; no need to draw these tiny leaves into the shadow map.
    c.set_cast_shadow(False)
    c.add_instances(xfs[k::3],False,True,False)
assert L.save_current_level()
u.log('NATURE_HEDGE_SAVED '+str(len(xfs)))

