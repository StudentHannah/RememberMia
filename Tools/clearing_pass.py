"""Frame the clearing and hide the edge-of-world horizon with a layered wooded ridge."""
import unreal as u, random, math
from collections import defaultdict
V=u.Vector
E=u.EditorAssetLibrary
L=u.get_editor_subsystem(u.LevelEditorSubsystem)
A=u.get_editor_subsystem(u.EditorActorSubsystem)
root='/Game/RememberMia'
assert L.load_level(root+'/Maps/L_RememberMia')
rng=random.Random(631)
fol=E.load_asset(root+'/Meshes/SM_FoliageCluster')
shrub=E.load_asset(root+'/Meshes/SM_ShrubCluster')
sphere=E.load_asset('/Engine/BasicShapes/Sphere')
trunk=E.load_asset('/Engine/BasicShapes/Cylinder')
cube=E.load_asset('/Engine/BasicShapes/Cube')
bp=E.load_asset(root+'/Blueprints/BP_ScatterCluster').generated_class()
group=defaultdict(list)
def cluster(mesh,mat,xyz,sc,yaw=0):
    group[(mesh,mat)].append(u.Transform(location=V(*xyz),rotation=u.Rotator(yaw=yaw),scale=V(*sc)))
for j,x in enumerate((9400,10320,11350)):
    for i in range(-5,6):
        y=i*560+(j%2)*210
        z=-80 if j==0 else 90+j*140
        cluster(sphere,'Leaf3' if j else 'Leaf0',(x,y,z),(11+rng.random()*4,8+rng.random()*5,4+j*2))
        h=rng.uniform(490,860)*(1+.12*j)
        top=z+140+h
        xx=x+rng.uniform(-240,150);yy=y+rng.uniform(-175,175)
        cluster(trunk,'Bark',(xx,yy,top-h*.50),(.43,.43,h/100),rng.uniform(0,360))
        for a in range(7):
            ph=a*2.399
            r=rng.uniform(58,156)
            cluster(fol,rng.choice(('Leaf0','Leaf1','Leaf3','Leaf4')),(xx+r*math.cos(ph),yy+r*math.sin(ph),top-rng.uniform(-75,225)),(2.5,2.1,1.9),rng.uniform(0,360))
for i in range(40):
    x=rng.uniform(8510,9240); y=rng.choice((-1,1))*rng.uniform(238,1000); z=rng.uniform(23,54)
    a=rng.uniform(.78,1.52)
    cluster(shrub,rng.choice(('Leaf0','Leaf1','Leaf4')),(x,y,z),(a,a,.81*a),rng.uniform(0,360))
for (mesh,name),xs in group.items():
    a=A.spawn_actor_from_class(bp,V(0,0,0))
    a.set_actor_label('Wooded ridge / '+name+' (%d)'%len(xs));a.set_folder_path('05 Clearing/Wooded ridge')
    c=a.get_component_by_class(u.InstancedStaticMeshComponent)
    c.set_static_mesh(mesh);c.set_material(0,E.load_asset(root+'/Materials/M_'+name))
    c.set_collision_profile_name('NoCollision');c.add_instances(xs,False,True,False)
for (xyz,scale) in [((9680,0,245),(.28,138,4.9)),((-8300,0,245),(.28,138,4.9)),((690,6760,245),(182,.28,4.9)),((690,-6760,245),(182,.28,4.9))]:
    a=A.spawn_actor_from_class(u.StaticMeshActor,V(*xyz));a.set_actor_label('Hidden perimeter collision');a.set_folder_path('07 Gameplay/Bounds')
    c=a.get_component_by_class(u.StaticMeshComponent);c.set_static_mesh(cube);c.set_collision_profile_name('BlockAll')
    a.set_actor_scale3d(V(*scale));a.set_actor_hidden_in_game(True);a.set_is_temporarily_hidden_in_editor(True)
for a in A.get_all_level_actors():
    if isinstance(a,u.PostProcessVolume):
        a.modify();s=a.get_editor_property('settings')
        s.set_editor_property('override_color_gain',True)
        s.set_editor_property('color_gain',u.Vector4(1.13,1.03,.86,1))
        a.set_editor_property('settings',s)
assert L.save_current_level()
u.log('MIA_CLEARING_SAVED enclosed woodland backdrop and perimeter')
