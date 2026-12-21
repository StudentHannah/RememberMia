"""Independent naturalism revision, with deterministic instancing and CC0 source textures."""
import unreal as u
import os, math as m, random, glob, json
from collections import defaultdict
V=u.Vector; Rot=u.Rotator
P=os.path.dirname(__file__)
E=u.EditorAssetLibrary; M=u.MaterialEditingLibrary
A=u.get_editor_subsystem(u.EditorActorSubsystem); L=u.get_editor_subsystem(u.LevelEditorSubsystem)
BASE='/Game/RememberMia'
ROOT=BASE+'/Naturalism'
MAP=BASE+'/Maps/L_RememberMia_Natur'
MP=u.MaterialProperty
R=random.Random(840617)
def load(p):
    a=E.load_asset(p)
    assert a,p
    return a
def prop(o,k,v):
    o.set_editor_property(k,v)
def opt(o,k,v):
    try:prop(o,k,v)
    except Exception as e:u.log_warning('NATURE_OPTION '+k+' '+str(e))
def asset(group,name,cls,fac):
    p=ROOT+'/'+group+'/'+name
    return load(p) if E.does_asset_exist(p) else u.AssetToolsHelpers.get_asset_tools().create_asset(name,ROOT+'/'+group,cls,fac)
def node(a,cl,x,y,**attrs):
    o=M.create_material_expression(a,getattr(u,'MaterialExpression'+cl),x,y)
    for k,v in attrs.items():prop(o,k,v)
    return o
def linked(a,out,b,key):
    if M.connect_material_expressions(a,out,b,key):return
    if key=='Input' and M.connect_material_expressions(a,out,b,''):return
    if not out:
        for alt in ('XYZ','RGBA','RGB','Result'):
            if M.connect_material_expressions(a,alt,b,key):return
            if key=='Input' and M.connect_material_expressions(a,alt,b,''):return
    raise RuntimeError(f'{a.get_class().get_name()}:{out} -> {b.get_class().get_name()}:{key}')
def setmp(a,out,mp):assert M.connect_material_property(a,out,mp),str(mp)
def save(a):assert E.save_loaded_asset(a,False),a.get_name()
def tex(name):
    key=ROOT+'/Textures/'+name
    if E.does_asset_exist(key):return load(key)
    t=u.AssetImportTask(); t.filename=os.path.join(P,'textures',name+'.jpg');t.destination_path=ROOT+'/Textures';t.destination_name=name;t.automated=True;t.save=False
    u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
    a=load(key)
    if name.endswith('_Normal'):prop(a,'compression_settings',u.TextureCompressionSettings.TC_NORMALMAP)
    if not name.endswith('_Color'):prop(a,'srgb',False)
    save(a);return a
def color(*c):return u.LinearColor(*c,1)
def smat(name,key,tile,world=False,tint=(1,1,1),blend=None):
    a=asset('Materials','M_'+name,u.Material,u.MaterialFactoryNew())
    if M.get_material_property_input_node(a,MP.MP_BASE_COLOR):return a
    if world:
        p=node(a,'WorldPosition',-1220,170)
        mask=node(a,'ComponentMask',-1040,170,r=True,g=True)
        uv=node(a,'Multiply',-850,170,const_b=1/tile)
        linked(p,'',mask,'Input'); linked(mask,'',uv,'A')
    else:
        uv=node(a,'TextureCoordinate',-850,140,u_tiling=tile[0],v_tiling=tile[1])
    d=node(a,'TextureSample',-650,-160,texture=tex('T_'+key+'_Color'))
    n=node(a,'TextureSample',-650,180,texture=tex('T_'+key+'_Normal'),sampler_type=u.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    q=node(a,'TextureSample',-650,500,texture=tex('T_'+key+'_Rough'),sampler_type=u.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    for b in (d,n,q):linked(uv,'',b,'UVs')
    cn=node(a,'Constant3Vector',-620,-390,constant=color(*tint))
    mul=node(a,'Multiply',-340,-180)
    linked(cn,'',mul,'B'); linked(d,'RGB',mul,'A')
    surface=mul
    if world and blend:
        p2=node(a,'Multiply',-830,-655,const_b=.00046); linked(mask,'',p2,'A')
        ve=node(a,'TextureSample',-630,-710,texture=tex('T_'+blend+'_Color'));linked(p2,'',ve,'UVs')
        adjust=node(a,'Multiply',-450,-630,const_b=.82);linked(ve,'RGB',adjust,'A')
        l=node(a,'LinearInterpolate',-190,-245,const_alpha=.23);linked(mul,'',l,'A');linked(adjust,'',l,'B');surface=l
    setmp(surface,'',MP.MP_BASE_COLOR);setmp(n,'RGB',MP.MP_NORMAL);setmp(q,'R',MP.MP_ROUGHNESS)
    M.recompile_material(a);save(a);return a
def leafmat(name,tones):
    a=asset('Materials','M_'+name,u.Material,u.MaterialFactoryNew())
    if M.get_material_property_input_node(a,MP.MP_BASE_COLOR):return a
    prop(a,'two_sided',True)
    opt(a,'shading_model',u.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE)
    vc=node(a,'VertexColor',-540,-120)
    tc=node(a,'TextureCoordinate',-560,290)
    texleaf=node(a,'TextureSample',-360,250,texture=load(tones))
    linked(tc,'',texleaf,'UVs')
    shade=node(a,'LinearInterpolate',-160,40,const_alpha=.22)
    linked(vc,'',shade,'A');linked(texleaf,'RGB',shade,'B')
    setmp(shade,'',MP.MP_BASE_COLOR)
    ss=node(a,'Multiply',-130,300,const_b=.53);linked(shade,'',ss,'A')
    setmp(ss,'',MP.MP_SUBSURFACE_COLOR)
    setmp(node(a,'Constant',-130,550,r=.86),'',MP.MP_ROUGHNESS)
    M.recompile_material(a);save(a);return a
def mesh(name,verts,faces,uvs=None,cols=None):
    dest=ROOT+'/Meshes/SM_'+name
    if E.does_asset_exist(dest):return load(dest)
    buf=u.GeometryScriptSimpleMeshBuffers()
    prop(buf,'vertices',[V(*v) for v in verts])
    prop(buf,'triangles',[u.IntVector(*f) for f in faces])
    if uvs:prop(buf,'uv0',[u.Vector2D(*xy) for xy in uvs])
    if cols:opt(buf,'vertex_colors',[color(*rgb) for rgb in cols])
    dyn=u.DynamicMesh()
    u.GeometryScript_MeshEdits.append_buffers_to_mesh(dyn,buf)
    opts=u.GeometryScriptCreateNewStaticMeshAssetOptions()
    obj,_=u.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dyn,dest,opts)
    assert obj,name
    save(obj);return obj
def folmesh(name,seed,n,kind):
    rnd=random.Random(seed)
    v=[];f=[];uv=[];cs=[]
    palette={'broad':[(.046,.102,.018),(.064,.145,.028),(.095,.173,.035),(.138,.205,.048),(.21,.22,.059)],
    'pine':[(.022,.059,.030),(.038,.088,.037),(.070,.117,.045),(.10,.146,.053)],
    'hedge':[(.035,.069,.012),(.053,.108,.023),(.086,.145,.031),(.128,.165,.040),(.172,.198,.046)]}[kind]
    # The object's approx 100 cm envelope replaces one original crown cluster; each leaf has a folded midrib.
    for i in range(n):
        if kind=='hedge':
            x=rnd.uniform(-50,50); y=rnd.uniform(-50,50); z=rnd.uniform(-47,51)
        elif kind=='pine':
            t=rnd.random(); th=2*m.pi*rnd.random()
            rad=(1-t)*rnd.uniform(24,50)
            a=round(th/(2*m.pi)*9)*2*m.pi/9 + rnd.uniform(-.13,.14)+t*.7
            x=m.cos(a)*rad;y=m.sin(a)*rad;z=100*t-49+rnd.uniform(-5,5)
        else:
            th=2*m.pi*rnd.random();s=rnd.uniform(-1,1);rad=rnd.uniform(.48,1)**.45
            x=m.cos(th)*m.sqrt(1-s*s)*rad*51
            y=m.sin(th)*m.sqrt(1-s*s)*rad*51
            z=s*rad*47
        a=rnd.uniform(0,6.283);ux=m.cos(a);uy=m.sin(a);tilt=rnd.uniform(-.72,.72)
        leaf=rnd.uniform(2.0,5.5) if kind=='hedge' else rnd.uniform(2.7,7.3)
        w=leaf*(.31 if kind=='pine' else rnd.uniform(.42,.65))
        idx=len(v)
        for along,across,height in [(-.95,0,0),(-.24,-1,-.38),(.42,-.75,-.24),(1,0,.18),(.42,.75,-.29),(-.24,1,-.32),(0,0,.22)]:
            v.append((x+along*leaf*ux-across*w*uy,y+along*leaf*uy+across*w*ux,z+along*leaf*tilt+height*w))
            uv.append(((along+1)*.5,(across+1)*.5))
        rgb=rnd.choice(palette); gain=.67+.33*(rnd.random()*.6+(z+50)/100*.4)
        cs.extend([tuple(q*gain*t for q in rgb) for t in (.66,.82,.95,1.08,.96,.78,1.13)])
        f.extend((idx+j,idx+(j+1)%6,idx+6) for j in range(6))
    return mesh(name,v,f,uv,cs)
if not E.does_asset_exist(MAP):
    dupe=E.duplicate_asset(BASE+'/Maps/L_RememberMia',MAP)
    assert dupe,'map duplication failed'
    assert E.save_loaded_asset(dupe,False),'duplicate could not be saved'
assert L.load_level(MAP)
original=A.get_all_level_actors()
assert len(original)>100
assert not any(str(a.get_folder_path()).startswith('08 Naturalism') for a in original),'Run once per map'
u.log('NATURE_STAGE materials')
materials={
'Meadow':smat('Meadow','leafy_grass',210,True,(.87,.88,.79),'aerial_grass_rock'),
'Lane':smat('Lane','stony_dirt_path',245,True,(1.02,.92,.79),'leafy_grass'),
'Trail':smat('Trail','stony_dirt_path',190,True,(.86,.80,.71),'leafy_grass'),
'Bark':smat('Bark','bark_brown_02',(1.8,1.4)),
'PaleBark':smat('PaleBark','fever_tree_bark',(1.8,1.4),False,(.83,.80,.72)),
'Stone':smat('Wall','rough_block_wall',(1.08,.57),False,(.82,.81,.76)),
'Rock':smat('Rock','aerial_grass_rock',(1.10,1.1)),
'HedgeCore':smat('HedgeInterior','leafy_grass',(2.4,1.1),False,(.23,.32,.13)),
}
fol={}
leaf_tex=ROOT+'/Textures/T_leafy_grass_Color'
for j,k in enumerate(('broad','pine','hedge')):
    fol[k]=(folmesh('Leaves_'+k,818+j,(170,140,246)[j],k),leafmat('Foliage_'+k,leaf_tex))
u.log('NATURE_STAGE swaps')
stats=defaultdict(int)
forest_floor=[]
rock_src='/Game/RememberMia/Meshes/SM_Fieldstone'
stone=load(rock_src)
cube=load('/Engine/BasicShapes/Cube')
cyl=load('/Engine/BasicShapes/Cylinder')
old=lambda n:load(BASE+'/Materials/M_'+n)
visual=defaultdict(list)
def schedule(part,sm,mat,xyz,sc=(1,1,1),yaw=0,pitch=0,roll=0,cull=9000):
    visual[(part,sm,mat,cull)].append(u.Transform(location=V(*xyz),rotation=Rot(pitch=pitch,yaw=yaw,roll=roll),scale=V(*sc)))
def box(part,mat,xyz,dim,yaw=0,pitch=0,roll=0,cull=9000):
    schedule(part,cube,mat,xyz,tuple(d/100 for d in dim),yaw,pitch,roll,cull)
for a in original:
    f=str(a.get_folder_path());label=a.get_actor_label()
    for c in a.get_components_by_class(u.StaticMeshComponent):
        sm=c.get_editor_property('static_mesh')
        mt=c.get_material(0)
        if not sm or not mt:continue
        model=sm.get_name(); key=mt.get_name().removeprefix('M_')
        if key=='Meadow':
            c.set_material(0,materials['Meadow']);stats['textured_ground']+=1
        if key in ('Bark','PaleBark','HedgeCore'):
            c.set_material(0,materials[key]);stats['textured_'+key]+=1
        if key in ('Stone','StonePale'):
            c.set_material(0,materials['Rock' if model=='SM_Fieldstone' else 'Stone']);stats['textured_stone']+=1
        if label in ('Village_laneway','Clearing_trail','Forest_main_trail','Forest_loop') or (f.startswith('04 Hedge Maze/Walkways') and key in ('EarthLight','Earth')) or (f.startswith('02 Village/Gardens') and key=='EarthLight'):
            c.set_material(0,materials['Lane' if f.startswith('02') else 'Trail']);stats['textured_paths']+=1
        kind=None
        if '/Canopy' in f:
            kind='pine' if model=='Cone' else 'broad' if model=='SM_FoliageCluster' else None
        if f=='04 Hedge Maze/Hedges' and model=='SM_ShrubCluster':kind='hedge'
        if kind:
            c.set_static_mesh(fol[kind][0]);c.set_material(0,fol[kind][1])
            c.set_cast_shadow(True);stats['new_'+kind]+=c.get_instance_count() if isinstance(c,u.InstancedStaticMeshComponent) else 1
        if model=='SM_MeadowTuft' and '/Meadow tufts' in f and isinstance(c,u.InstancedStaticMeshComponent):
            for i in range(0,c.get_instance_count(),6):
                try:
                    success,xf=c.get_instance_transform(i,True)
                    if success:forest_floor.append(xf.translation)
                except (TypeError,AttributeError,ValueError):
                    break
u.log('NATURE_STAGE architecture')
oak=old('Oak');worn=old('WornWood');timber=old('Timber');iron=old('Iron');clay=old('Clay')
rock=materials['Rock'];stonewall=materials['Stone'];soil=materials['Trail'];leaves=fol['hedge'][1]
for idx,(x,y,sx,sy) in enumerate([(-6400,-1000,610,510),(-5240,950,740,530),(-4280,-970,675,525),(-3380,890,550,450)]):
    sgn=1 if y<0 else -1
    yy=y+sgn*(sy/2+17)
    dz=x+sx*.095
    part='Village/Cottage %02d'%(idx+1)
    # Three worn stone treads, a lintel canopy, framed window boxes, individual sash details.
    for j in range(3):
        box(part,stonewall,(dz,yy+sgn*(86-21*j),4+4*j),(128-8*j,34,8+8*j))
    for j in (-1,1):
        box(part,timber,(dz+j*58,yy+sgn*24,227),(7,49,12),pitch=0,roll=-sgn*31)
        box(part,oak,(dz+j*64,yy+sgn*33,259),(10,60,10))
    box(part,timber,(dz,yy+sgn*32,255),(145,68,10))
    box(part,clay,(dz,yy+sgn*34,267),(151,86,8),roll=-sgn*11)
    box(part,iron,(dz-36,yy+sgn*8,111),(12,4,4))
    box(part,iron,(dz-36,yy+sgn*8,176),(12,4,4))
    for off in (-.28,.32):
        wx=x+off*sx
        box(part,worn,(wx,yy+sgn*23,111),(113,31,18))
        box(part,soil,(wx,yy+sgn*23,121),(104,24,3))
        for j in range(4):
            schedule(part,fol['hedge'][0],leaves,(wx-38+25*j,yy+sgn*26,128+R.uniform(-3,4)),(.28,.26,.23),R.uniform(0,360),cull=5900)
        for j in (-1,1):
            box(part,oak,(wx+j*68,yy+sgn*9,155),(30,4,5))
            box(part,oak,(wx+j*68,yy+sgn*9,209),(30,4,5))
    # Rain barrel and offcut logs around the building, not in traversable corridors.
    bx=x+sx*.39;by=yy+sgn*75
    schedule(part,cyl,timber,(bx,by,35),(.55,.55,.69),cull=5200)
    for h in (11,51):
        schedule(part,cyl,iron,(bx,by,h),(.565,.565,.048),cull=5200)
    schedule(part,cyl,worn,(bx,by,70),(.55,.55,.049),cull=5200)
    for row in range(3):
        for j in range(5-row):
            schedule(part,cyl,materials['Bark'],(x-sx*.34+j*19+row*8,yy+sgn*(25+idx*3),9+row*16),(.18,.18,.51),0,0,90,cull=4900)
# The distant land edge is kept behind the original forest. Trail points are used to keep dressed verges out of walkable lanes.
TRAILS=[
 ([(-7400,-520),(-6100,-100),(-4850,110),(-3670,-50),(-2770,-120)],230,'Village/Verge'),
 ([(-2800,-120),(-2180,-520),(-1500,-890),(-750,-670),(-70,-50),(520,580),(1200,650),(1780,120),(2240,0),(2400,0)],168,'Woodland/Verge'),
 ([(-1650,-810),(-1000,-1460),(-120,-1480),(670,-890),(1130,190)],105,'Woodland/Loop'),
 ([(6350,0),(6790,0),(7200,140),(7710,130),(8080,20)],150,'Clearing/Verge')]
def pp_curve(points,step=35):
    p=[points[0]]+list(points)+[points[-1]]
    out=[]
    for i in range(1,len(p)-2):
        a,b,c,d=p[i-1:i+3];n=max(2,int(m.dist(b,c)/step))
        for j in range(n):
            t=j/n;out.append(tuple(.5*(2*b[k]+(-a[k]+c[k])*t+(2*a[k]-5*b[k]+4*c[k]-d[k])*t*t+(-a[k]+3*b[k]-3*c[k]+d[k])*t*t*t) for k in (0,1)))
    return out+[points[-1]]
def plant_assets(name):
    return [sm for p in E.list_assets(ROOT+'/Plants/'+name,True,False) if isinstance(sm:=E.load_asset(p),u.StaticMesh)]
ferns=plant_assets('fern_02'); grass=[x for x in plant_assets('grass_medium_01') if '_tiny_' not in x.get_name() and '_tall_' not in x.get_name()]; shrubs=plant_assets('shrub_04')
def put_plant(kind,arr,part,x,y,lo,hi,cull):
    if not arr:return False
    sm=R.choice(arr)
    b=sm.get_bounding_box()
    v=b.get_editor_property('max'); w=b.get_editor_property('min')
    span=max(v.x-w.x,v.y-w.y)
    if span<.05:return False
    s=R.uniform(lo,hi)/span
    # Some imported glTF origins are offset. Recenter to the actual local bounds.
    yaw=R.uniform(0,360);a=m.radians(yaw)
    ox=(v.x+w.x)*.5*s;oy=(v.y+w.y)*.5*s
    schedule(part,sm,None,(x-(ox*m.cos(a)-oy*m.sin(a)),y-(ox*m.sin(a)+oy*m.cos(a)),-w.z*s-.6),(s,s,s*R.uniform(.84,1.12)),yaw,cull=cull)
    stats[kind]+=1
    return True
u.log('NATURE_STAGE set_dressing '+str((len(ferns),len(grass),len(shrubs))))
for pts,half,part in TRAILS:
    points=pp_curve(pts)
    for i,(p,q) in enumerate(zip(points,points[1:])):
        th=m.atan2(q[1]-p[1],q[0]-p[0])
        for sd in (-1,1):
            x,y=p
            d=half+R.uniform(-38,49)
            gx=x-m.sin(th)*d*sd;gy=y+m.cos(th)*d*sd
            if gx>2300 and gx<6520:continue
            if R.random()<.66:
                put_plant('grass',grass,part,gx,gy,19,64,5350)
            if R.random()<.21:
                s=R.uniform(9,43)
                schedule(part,stone,rock,(gx,gy,s*.12),(s/100,s*.7/100,s*.48/100),R.uniform(0,360),R.uniform(-18,18),cull=5600)
            if 'Woodland' in part and i%3==0:
                dd=half+R.uniform(87,235)
                fx=x-m.sin(th)*dd*sd;fy=y+m.cos(th)*dd*sd
                if fx<2270:
                    put_plant('ferns',ferns,part,fx,fy,55,145,8200)
                    if R.random()<.48:put_plant('shrubs',shrubs,part,fx+R.uniform(-55,55),fy+R.uniform(-80,80),45,114,7900)
# Additional patches make alternating low vegetation and exposed earth around the bench.
for i in range(105):
    a=R.uniform(0,6.28);r=R.uniform(225,736)
    x=8215+m.cos(a)*r;y=18+m.sin(a)*r*.73
    if x<8175 and abs(y)<170:continue
    put_plant('grass',grass,'Clearing/Flower bank',x,y,34,64,5000)
    if i%7==0:put_plant('ferns',ferns,'Clearing/Flower bank',x,y,63,119,6500)
for i in range(95):
    x=R.uniform(2380,6590);y=R.choice((-1,1))*R.uniform(1860,2060)
    if i%3:put_plant('grass',grass,'Maze/Outer bank',x,y,28,58,6200)
    else:put_plant('ferns',ferns,'Maze/Outer bank',x,y,58,103,6200)

# Ground undulations remain outside the playable routes, with an embedded skirt and smooth top normals.
def mound(name,seed):
    rr=random.Random(seed); verts=[];f=[];uv=[]
    for j in range(17):
        for i in range(17):
            x=(i-8)*6.25;y=(j-8)*6.25
            d=m.sqrt(x*x+y*y)/49
            h=max(0,1-d*d)**2.1*(44+4*m.cos(x*.17)+6*m.sin(y*.08+x*.09))-2
            verts.append((x,y,h));uv.append((i/16,j/16))
    for j in range(16):
        for i in range(16):
            p=j*17+i
            f.extend([(p,p+1,p+17),(p+1,p+18,p+17)])
    return mesh(name,verts,f,uv)
bank=mound('WoodlandBank',9)
for idx in range(118):
    x=R.uniform(-7930,9050)
    side=R.choice((-1,1)); y=side*R.uniform(2820,5600)
    schedule('Woodland/Peripheral banks',bank,materials['Meadow'],(x,y,0),(R.uniform(6.6,12.8),R.uniform(4.5,10),R.uniform(1.7,5.2)),R.uniform(0,360),cull=16000)

cls=load(BASE+'/Blueprints/BP_ScatterCluster').generated_class()
for idx,((part,sm,mt,cull), instances) in enumerate(visual.items(),1):
    a=A.spawn_actor_from_class(cls,V(0,0,0))
    a.set_actor_label('%s | %s (%d)'%(part.split('/')[-1],sm.get_name(),len(instances)))
    a.set_folder_path('08 Naturalism/'+part)
    c=a.get_component_by_class(u.InstancedStaticMeshComponent)
    c.set_static_mesh(sm)
    if mt:c.set_material(0,mt)
    c.set_collision_profile_name('NoCollision')
    c.set_cull_distances(int(cull*.85),cull)
    c.add_instances(instances,False,True,False)
    stats['new_scatter_instances']+=len(instances)
# A warm grazing sun, a neutral sky fill, and restrained distance fog.
for a in original:
    if isinstance(a,u.DirectionalLight):
        a.set_actor_rotation(Rot(pitch=-16,yaw=153),False)
        c=a.get_component_by_class(u.DirectionalLightComponent)
        opt(c,'intensity',8.5);opt(c,'light_color',u.Color(255,215,173,255))
        opt(c,'volumetric_scattering_intensity',.83)
        c.set_light_source_angle(.85)
    if isinstance(a,u.SkyLight):
        a.get_component_by_class(u.SkyLightComponent).set_intensity(.95)
    if isinstance(a,u.ExponentialHeightFog):
        c=a.get_component_by_class(u.ExponentialHeightFogComponent)
        opt(c,'fog_density',.013);opt(c,'fog_height_falloff',.35)
        c.set_volumetric_fog(True);c.set_volumetric_fog_extinction_scale(.86)
        c.set_volumetric_fog_scattering_distribution(.53)
    if isinstance(a,u.PostProcessVolume):
        s=a.get_editor_property('settings')
        for k,v in [('override_auto_exposure_min_brightness',True),('override_auto_exposure_max_brightness',True),('auto_exposure_min_brightness',-.5),('auto_exposure_max_brightness',2.5),('override_bloom_intensity',True),('bloom_intensity',.18)]:opt(s,k,v)
        prop(a,'settings',s)
u.get_editor_subsystem(u.UnrealEditorSubsystem).set_level_viewport_camera_info(V(-6810,-330,176),Rot(pitch=-1,yaw=17))
assert L.save_current_level()
with open(os.path.join(P,'changes.json'),'w') as f:json.dump(dict(stats),f,indent=2)
u.log('NATURE_SAVED '+str(dict(stats)))

