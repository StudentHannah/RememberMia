"""Rebuild the four leaky roof silhouettes on the optional naturalism map."""
import unreal as u
import os,json,math as m
V=u.Vector; E=u.EditorAssetLibrary
L=u.get_editor_subsystem(u.LevelEditorSubsystem); A=u.get_editor_subsystem(u.EditorActorSubsystem)
root='/Game/RememberMia'
mp=root+'/Maps/L_RememberMia_Natur'
out=root+'/Naturalism/Meshes'
assert L.load_level(mp)
all_actors=A.get_all_level_actors()
assert any(str(a.get_folder_path()).startswith('08 Naturalism') for a in all_actors)
def mesh(name,v,t,uv):
    p=out+'/SM_'+name
    if E.does_asset_exist(p):return E.load_asset(p)
    b=u.GeometryScriptSimpleMeshBuffers()
    b.set_editor_property('vertices',[V(*i) for i in v])
    b.set_editor_property('triangles',[u.IntVector(*i) for i in t])
    b.set_editor_property('uv0',[u.Vector2D(*i) for i in uv])
    d=u.DynamicMesh()
    u.GeometryScript_MeshEdits.append_buffers_to_mesh(d,b)
    result,_=u.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(d,p,u.GeometryScriptCreateNewStaticMeshAssetOptions())
    assert result
    assert E.save_loaded_asset(result,False)
    return result
def place(label,f,sm,mat,loc,sc=(1,1,1),rotation=None):
    a=A.spawn_actor_from_class(u.StaticMeshActor,V(*loc),rotation or u.Rotator())
    a.set_actor_label(label);a.set_folder_path(f)
    c=a.get_component_by_class(u.StaticMeshComponent);c.set_static_mesh(sm);c.set_material(0,mat);c.set_collision_profile_name('NoCollision')
    a.set_actor_scale3d(V(*sc))
    return a
def material(key):return E.load_asset(root+'/Materials/M_'+key)
timber=material('Timber');clay=material('Clay');shade=material('ClayShade');iron=material('Iron')
cube=E.load_asset('/Engine/BasicShapes/Cube')
cyl=E.load_asset('/Engine/BasicShapes/Cylinder')
done=[]
for idx,(x,y,sx,sy) in enumerate([(-6400,-1000,610,510),(-5240,950,740,530),(-4280,-970,675,525),(-3380,890,550,450)],1):
    f='02 Village/Cottages/Cottage_%02d'%idx
    area=[a for a in all_actors if str(a.get_folder_path())==f]
    house=next(a for a in area if a.get_actor_label()=='Plastered house')
    walls=house.get_component_by_class(u.StaticMeshComponent).get_material(0)
    top=house.get_actor_location().z+house.get_actor_scale3d().z*50
    for a in area:
        for c in a.get_components_by_class(u.StaticMeshComponent):
            sm=c.get_editor_property('static_mesh'); mat=c.get_material(0)
            if (sm and sm.get_name()=='SM_GableBody') or (mat and mat.get_name() in ('M_Clay','M_ClayShade')):
                c.set_visibility(False,True);c.set_collision_profile_name('NoCollision')
    f='08 Naturalism/Village/Roof_%02d'%idx
    hx=sx*.5;hy=sy*.5;rise=sx*.23; dx=35;dy=33
    # All roof surfaces and gables share the same ridge and slope, including slightly uneven eaves.
    up=rise+12
    eave=12-dx*rise/hx
    verts=[];uv=[];tris=[]
    def quad(a,b,c,d,uu=1.,vv=1.):
        i=len(verts); verts.extend((a,b,c,d));uv.extend(((0,0),(uu,0),(0,vv),(uu,vv)));tris.extend(((i,i+1,i+2),(i+1,i+3,i+2)))
    quad((-hx-dx,-hy-dy,eave),(0,-hy-dy,up),(-hx-dx,hy+dy,eave),(0,hy+dy,up),sx/272,sy/220)
    quad((0,-hy-dy,up),(hx+dx,-hy-dy,eave),(0,hy+dy,up),(hx+dx,hy+dy,eave),sx/272,sy/220)
    # Backfaces under eaves; leave only the outer tiled surface visible on the ridge.
    quad((0,-hy-dy,up-8),(-hx-dx,-hy-dy,eave-8),(0,hy+dy,up-8),(-hx-dx,hy+dy,eave-8),sx/272,sy/220)
    quad((hx+dx,-hy-dy,eave-8),(0,-hy-dy,up-8),(hx+dx,hy+dy,eave-8),(0,hy+dy,up-8),sx/272,sy/220)
    sm=mesh('TileRoof_%02d'%idx,verts,tris,uv)
    place('Continuous terracotta roof',f,sm,clay,(x,y,top))
    gv=[(-hx,-hy,-3),(hx,-hy,-3),(0,-hy,rise+4),(hx,hy,-3),(-hx,hy,-3),(0,hy,rise+4)]
    gs=mesh('GableInfill_%02d'%idx,gv,[(0,1,2),(3,4,5)],[(0,0),(1,0),(.5,1),(0,0),(1,0),(.5,1)])
    place('Plaster gables',f,gs,walls,(x,y,top))
    for sign in (-1,1):
        for yy in (-hy-dy,hy+dy):
            a=V(sign*(hx+dx),yy,eave-3);b=V(0,yy,up-3)
            rot=u.MathLibrary.make_rot_from_x(b-a)
            center=(a+b)*.5
            place('Timber bargeboard',f,cube,timber,(x+center.x,y+center.y,top+center.z),((b-a).length()/100,.09,.13),rot)
        # Half-round rain gutter silhouette, with a proper outlet beside the house.
        gx=x+sign*(hx+dx+3)
        place('Eave gutter',f,cyl,iron,(gx,y,top+eave-9),(.105,.105,(sy+dy*2)/100),u.Rotator(roll=90))
        place('Gutter downpipe',f,cyl,iron,(gx,y-hy+22,(top+eave)/2+12),(.068,.068,(top+eave-33)/100))
    place('Terracotta ridge cap',f,cyl,shade,(x,y,top+up+3),(.22,.22,(sy+dy*2+9)/100),u.Rotator(roll=90))
    done.append(idx)
assert L.save_current_level()
u.log('NATURE_ROOFS_SAVED '+str(done))

