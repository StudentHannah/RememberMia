"""Deterministic editor-only builder for the Remember Mia environment."""
import unreal as u
import math as m, random, json, os, heapq, traceback
from collections import defaultdict, deque
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT='/Game/RememberMia'
MAP=ROOT+'/Maps/L_RememberMia'
E=u.EditorAssetLibrary
L=u.get_editor_subsystem(u.LevelEditorSubsystem)
A=u.get_editor_subsystem(u.EditorActorSubsystem)
R=random.Random(137)
V=u.Vector
def rot(yaw=0,pitch=0,roll=0): return u.Rotator(pitch=pitch,yaw=yaw,roll=roll)
def prop(obj,k,v): obj.set_editor_property(k,v)
def tryprop(obj,k,v):
    try: prop(obj,k,v)
    except Exception as e: u.log_warning('MIA optional '+k+' '+str(e))
def color(hex):
    c=[int(hex[i:i+2],16)/255 for i in (0,2,4)]
    return u.LinearColor(*[x/12.92 if x<0.04045 else ((x+0.055)/1.055)**2.4 for x in c],1.0)
def linear(hex):
    return u.Color(*[int(hex[i:i+2],16) for i in (0,2,4)],255)
def add(cls,xyz,label,folder,r=None):
    a=A.spawn_actor_from_class(cls,V(*xyz),r or rot())
    if not a: raise RuntimeError('spawn '+label)
    a.set_actor_label(label); a.set_folder_path(folder)
    return a
def file_asset(section,name): return ROOT+'/'+section+'/'+name
def make_mat(name,c,rough=0.82,emissive=0.0,moss=False):
    path=file_asset('Materials',name)
    if E.does_asset_exist(path): return E.load_asset(path)
    a=u.AssetToolsHelpers.get_asset_tools().create_asset(name,ROOT+'/Materials',u.Material,u.MaterialFactoryNew())
    M=u.MaterialEditingLibrary
    node=M.create_material_expression(a,u.MaterialExpressionConstant3Vector,-750,0); prop(node,'constant',color(c))
    out=node
    if moss:
        texture=E.load_asset('/Engine/StarterContent/Textures/T_ground_Moss_D')
        if texture:
            sample=M.create_material_expression(a,u.MaterialExpressionTextureSample,-720,230); prop(sample,'texture',texture)
            uv=M.create_material_expression(a,u.MaterialExpressionTextureCoordinate,-1000,240); prop(uv,'u_tiling',70.); prop(uv,'v_tiling',55.)
            M.connect_material_expressions(uv,'',sample,'UVs')
            mix=M.create_material_expression(a,u.MaterialExpressionLinearInterpolate,-290,0); prop(mix,'const_alpha',0.48)
            M.connect_material_expressions(node,'',mix,'A'); M.connect_material_expressions(sample,'RGB',mix,'B')
            out=mix
    M.connect_material_property(out,'',u.MaterialProperty.MP_BASE_COLOR)
    rc=M.create_material_expression(a,u.MaterialExpressionConstant,-320,150); prop(rc,'r',rough)
    M.connect_material_property(rc,'',u.MaterialProperty.MP_ROUGHNESS)
    if emissive:
        n=M.create_material_expression(a,u.MaterialExpressionConstant3Vector,-700,400)
        ec=color(c); prop(n,'constant',u.LinearColor(ec.r*emissive,ec.g*emissive,ec.b*emissive,1.))
        M.connect_material_property(n,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
    M.recompile_material(a); E.save_loaded_asset(a,False)
    return a
def obj(name,verts,faces):
    path=file_asset('Meshes',name)
    if E.does_asset_exist(path): return E.load_asset(path)
    folder=os.path.join(P,'Tools','MeshSources'); os.makedirs(folder,exist_ok=True)
    file=os.path.join(folder,name+'.obj')
    with open(file,'w') as f:
        f.write('o '+name+'\n')
        for x,y,z in verts: f.write(f'v {x:.4f} {z:.4f} {-y:.4f}\n')
        f.write('s 1\n')
        for face in faces: f.write('f '+' '.join(str(i+1) for i in face)+'\n')
    t=u.AssetImportTask(); t.filename=file; t.destination_path=ROOT+'/Meshes'; t.destination_name=name; t.automated=True; t.save=True
    opts=u.FbxImportUI()
    for k,v in [('import_materials',False),('import_textures',False),('import_as_skeletal',False),('import_mesh',True)]: tryprop(opts,k,v)
    data=opts.static_mesh_import_data
    for k,v in [('auto_generate_collision',False),('combine_meshes',True),('generate_lightmap_u_vs',False)]: tryprop(data,k,v)
    t.options=opts
    u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
    return E.load_asset(path) if E.does_asset_exist(path) else next((a for a in t.get_objects() if isinstance(a,u.StaticMesh)),None)
def clump(name,seed,n,lobes):
    rng=random.Random(seed); vs=[]; fs=[]
    for i in range(lobes):
        theta=2*m.pi*i/lobes
        if not i: cx=cy=0; cz=3
        else: cx=m.cos(theta)*rng.uniform(14,32); cy=m.sin(theta)*rng.uniform(16,33); cz=rng.uniform(-15,12)
        rx,ry,rz=[rng.uniform(21,38) for _ in range(3)]
        start=len(vs); vs.append((cx,cy,cz+rz))
        for ring in range(1,6):
            lat=m.pi*ring/6
            for j in range(n):
                ph=(j+0.18*(ring%2))*2*m.pi/n; q=rng.uniform(0.82,1.16)
                vs.append((cx+rx*q*m.sin(lat)*m.cos(ph),cy+ry*q*m.sin(lat)*m.sin(ph),cz+rz*q*m.cos(lat)))
        bot=len(vs); vs.append((cx,cy,cz-rz))
        for j in range(n):
            k=(j+1)%n; fs.append((start,start+1+j,start+1+k))
            for ring in range(4):
                a=start+1+ring*n; b=a+n
                fs.extend([(a+j,b+j,a+k),(a+k,b+j,b+k)])
            a=start+1+4*n; fs.append((a+j,bot,a+k))
    return obj(name,vs,fs)
def blades():
    rng=random.Random(421); vs=[]; fs=[]
    for i in range(11):
        th=rng.uniform(0,6.283); r=rng.uniform(0,17); x=r*m.cos(th); y=r*m.sin(th)
        h=rng.uniform(17,44); w=rng.uniform(1,3.8); d=rng.uniform(4,17); b=len(vs)
        xx,yy=m.cos(th),m.sin(th)
        vs.extend([(x-w*yy,y+w*xx,0),(x+w*yy,y-w*xx,0),(x+xx*d*.4-w*.65*yy,y+yy*d*.4+w*.65*xx,h*.65),(x+xx*d*.4+w*.65*yy,y+yy*d*.4-w*.65*xx,h*.65),(x+xx*d,y+yy*d,h)])
        fs.extend([(b,b+1,b+2),(b+1,b+3,b+2),(b+2,b+3,b+4)])
    return obj('SM_MeadowTuft',vs,fs)
def roof_mesh():
    vs=[(-50,-50,0),(50,-50,0),(50,50,0),(-50,50,0),(0,-50,50),(0,50,50)]
    return obj('SM_GableBody',vs,[(0,1,4),(2,3,5),(0,4,5,3),(4,1,2,5),(0,3,2,1)])
def build():
    if E.does_asset_exist(MAP): raise RuntimeError('Level already exists; not overwriting')
    if not L.new_level(MAP): raise RuntimeError('Failed opening new level')
    mesh={}
    for name in ('Cube','Sphere','Cylinder','Cone'):
        mesh[name]=E.load_asset('/Engine/BasicShapes/'+name)
        if not mesh[name]: raise RuntimeError('Missing '+name)
    for k,fn,fall in [('Foliage',lambda: clump('SM_FoliageCluster',421,10,7),'Sphere'),
                      ('Shrub',lambda: clump('SM_ShrubCluster',42,9,5),'Sphere'),
                      ('Rock',lambda: clump('SM_Fieldstone',122,9,1),'Sphere'),
                      ('Grass',blades,'Cone'),('Gable',roof_mesh,'Cube')]:
        try: mesh[k]=fn() or mesh[fall]
        except Exception as ex: u.log_warning('MIA mesh '+k+' '+str(ex)); mesh[k]=mesh[fall]
    palette={
    'Earth':('554537',.96),'EarthLight':('695846',.97),'Ruts':('44372B',.96),'Meadow':('5B593B',.92),
    'Litter':('4D4430',.98),'Clay':('965B48',.88),'ClayShade':('714B45',.89),'Oak':('4C3327',.91),
    'Timber':('644936',.87),'WornWood':('80664F',.83),'Bark':('51443A',.95),'PaleBark':('939083',.89),
    'PlasterCream':('C9B493',.83),'PlasterSage':('8E9A82',.87),'PlasterRose':('B78D7F',.89),
    'PlasterWarm':('C5A677',.9),'Stone':('777167',.94),'StonePale':('989083',.91),'Crevice':('302D29',.9),
    'Glass':('7A9290',.37),'WindowLit':('C49C68',.62,.65),'Shutter':('687D70',.89),
    'Leaf0':('485634',.87),'Leaf1':('626E40',.91),'Leaf2':('7B7847',.88),'Leaf3':('354D44',.92),
    'Leaf4':('536F54',.88),'Leaf5':('7A8456',.89),'HedgeCore':('344C30',.94),
    'Grass0':('656C43',.92),'Grass1':('8A8651',.93),'Grass2':('5B6E53',.91),
    'PetalIvory':('E2D6BA',.81),'PetalPink':('C58A91',.8),'PetalViolet':('9E8DB5',.8),'PetalGold':('CCA86C',.79),'Iron':('453D39',.53)}
    mat={}
    for k,values in palette.items(): mat[k]=make_mat('M_'+k,*values,moss=k=='Meadow')
    if hasattr(u.MaterialEditingLibrary,'recompile_material'):
        for k in ('Grass0','Grass1','Grass2'):
            tryprop(mat[k],'two_sided',True); u.MaterialEditingLibrary.recompile_material(mat[k]); E.save_loaded_asset(mat[k],False)
    batch=defaultdict(list)
    def place(s,material,xyz,scale,folder,label=None,yaw=0,pitch=0,roll=0,block=False,cull=0):
        batch[(folder,s,material,block,cull)].append((xyz,scale,rot(yaw,pitch,roll),label))
    def box(mat,xyz,dims,folder,label=None,**kw):
        place('Cube',mat,xyz,tuple(d/100 for d in dims),folder,label,**kw)
    def sphere(mat,xyz,dims,folder,label=None,shape='Sphere',**kw):
        place(shape,mat,xyz,tuple(d/100 for d in dims),folder,label,**kw)
    def beam(mat,a,b,w,folder,label=None,shape='Cube',block=False):
        delta=[b[i]-a[i] for i in range(3)]; ln=m.sqrt(sum(x*x for x in delta))
        mid=tuple((a[i]+b[i])/2 for i in range(3))
        if shape=='Cylinder':
            r=u.MathLibrary.make_rot_from_z(V(*delta)); batch[(folder,shape,mat,block,0)].append((mid,(w/100,w/100,ln/100),r,label))
        else:
            r=u.MathLibrary.make_rot_from_x(V(*delta)); batch[(folder,shape,mat,block,0)].append((mid,(ln/100,w/100,w/100),r,label))
    F='01 Terrain'; D='02 Village'; T='03 Forest'; H='04 Hedge Maze'; C='05 Clearing'; S='06 Sky and Lighting'; G='07 Gameplay'
    box('Meadow',(640,0,-109),(18200,13800,218),F,'Continuous walkable ground',block=True)
    path_segments=[]
    def curve(points,step=0.15):
        p=[points[0]]+list(points)+[points[-1]]
        out=[]
        for i in range(1,len(p)-2):
            a,b,c,d=p[i-1:i+3]
            for j in range(7):
                t=j/7; out.append(tuple(.5*((2*b[k])+(-a[k]+c[k])*t+(2*a[k]-5*b[k]+4*c[k]-d[k])*t*t+(-a[k]+3*b[k]-3*c[k]+d[k])*t*t*t) for k in range(2)))
        return out+[points[-1]]
    def path(points,width,key,category,track=False):
        for a,b in zip(points,points[1:]):
            dx=b[0]-a[0];dy=b[1]-a[1]; d=m.hypot(dx,dy); yaw=m.degrees(m.atan2(dy,dx)); cx=(a[0]+b[0])/2; cy=(a[1]+b[1])/2
            # Rounded shoulders overlap the neighboring segment.
            box(key,(cx,cy,2.4),(d+width*.52,width,5),category,yaw=yaw)
            sphere(key,(b[0],b[1],1.7),(width,width,9),category)
            path_segments.append((a,b,width*.5))
            if track:
                for s in (-.26,.26):
                    ofs=s*width; box('Ruts',(cx-dy/d*ofs,cy+dx/d*ofs,5.1),(d+28,28,1),category,yaw=yaw)
    def nearest(x,y):
        best=1e9
        for a,b,w in path_segments:
            dx=b[0]-a[0]; dy=b[1]-a[1]; length2=dx*dx+dy*dy
            t=max(0,min(1,((x-a[0])*dx+(y-a[1])*dy)/length2)) if length2 else 0
            best=min(best,m.hypot(x-a[0]-dx*t,y-a[1]-dy*t)-w)
        return best
    path(curve([(-7400,-520),(-6100,-100),(-4850,110),(-3670,-50),(-2770,-120)]),455,'EarthLight',D+'/Lanes',True)
    path(curve([(-2780,-120),(-2180,-520),(-1500,-890),(-750,-670),(-70,-50),(520,580),(1200,650),(1780,120),(2240,0),(2400,0)]),325,'Earth',T+'/Trails')
    path(curve([(-1650,-810),(-1000,-1460),(-120,-1480),(670,-890),(1130,190)]),198,'Litter',T+'/Trails')
    path(curve([(6350,0),(6790,0),(7200,140),(7710,130),(8080,20)]),285,'EarthLight',C+'/Arrival')
    def cottage(i,x,y,sx,sy,sgn,tone):
        f=D+'/Cottages/Cottage_%02d'%i
        h=295+R.uniform(-12,23); e=h+20; dz=sx*.23; hy=sy/2; hx=sx/2
        box('Stone',(x,y,25),(sx+26,sy+22,50),f,'Stone plinth',block=True)
        box(tone,(x,y,53+h/2),(sx,sy,h),f,'Plastered house',block=True)
        place('Gable',tone,(x,y,e+32),(sx/100,sy/100,dz/50),f)
        for side in (-1,1):
            angle=m.degrees(m.atan2(dz,hx)); lh=m.hypot(hx+35,dz)
            box('Clay',(x+side*hx/2,y,e+32+dz*.52),(lh+30,sy+60,22),f,pitch=angle*side)
            for row in range(1,8):
                t=row/8
                box('ClayShade',(x+side*hx*t,y,e+46+dz*(1-t)),(9,sy+69,7),f)
        box('ClayShade',(x,y,e+39+dz),(27,sy+76,21),f)
        chx=x+hx*.54; chy=y+hy*.40
        box('Stone',(chx,chy,e+dz*.55+85),(86,72,235),f)
        box('StonePale',(chx,chy,e+dz*.55+208),(101,87,16),f)
        yy=y+sgn*(hy+7)
        door=x+sx*.095
        box('Timber',(door,yy,135),(102,12,206),f)
        for side in (-1,1):
            box('Oak',(door+side*54,yy+sgn*6,136),(11,18,218),f)
        box('Oak',(door,yy+sgn*6,244),(117,18,14),f)
        sphere('Iron',(door+31,yy+sgn*12,136),(10,9,10),f)
        box('Stone',(door,yy+sgn*30,14),(137,70,28),f)
        for j,dx in enumerate((-sx*.28,sx*.32)):
            bx=x+dx; z=181; wy=yy+sgn*5
            box('Oak',(bx,wy,z),(105,15,114),f)
            box('WindowLit' if j==0 else 'Glass',(bx,wy+sgn*8,z),(86,6,96),f)
            for k in (-1,0,1):
                box('WornWood',(bx+k*42,wy+sgn*13,z),(6,7,103),f)
            box('WornWood',(bx,wy+sgn*13,z),(89,7,6),f)
            for ss in (-1,1):
                box('Shutter',(bx+ss*67,wy,z),(29,10,107),f)
            box('StonePale',(bx,wy+sgn*15,z-63),(115,29,13),f)
        for xx in (x-hx+11,x+hx-11):
            box('Timber',(xx,yy,171),(17,13,300),f)
        box('Timber',(x,yy,293),(sx,14,17),f)
        return door,yy
    def fence(a,b,f):
        dx=b[0]-a[0];dy=b[1]-a[1]; length=m.hypot(dx,dy); n=max(1,int(length/170))
        for i in range(n+1):
            t=i/n; x=a[0]+dx*t;y=a[1]+dy*t
            box('Timber',(x,y,52),(16,16,104),f,block=True)
            sphere('Oak',(x,y,106),(25,25,11),f,shape='Cone')
        for z in (41,75):
            beam('WornWood',(a[0],a[1],z),(b[0],b[1],z),11,f,block=True)
    def flower(x,y,z,f,key,sc=1):
        sphere('Grass2',(x,y,z+17*sc),(2.5*sc,2.5*sc,32*sc),f,shape='Cylinder',cull=5000)
        sphere('PetalGold',(x,y,z+34*sc),(6*sc,6*sc,4*sc),f,cull=5000)
        for j in range(4):
            a=j*m.pi/2
            sphere(key,(x+5*sc*m.cos(a),y+5*sc*m.sin(a),z+34*sc),(9*sc,6*sc,4*sc),f,yaw=a*180/m.pi,cull=5000)
    for i,(x,y,sx,sy,tone) in enumerate([(-6400,-1000,610,510,'PlasterCream'),(-5240,950,740,530,'PlasterSage'),(-4280,-970,675,525,'PlasterRose'),(-3380,890,550,450,'PlasterWarm')],1):
        sgn=1 if y<0 else -1
        door,yy=cottage(i,x,y,sx,sy,sgn,tone); g=D+'/Gardens/Garden_%02d'%i
        near=yy+sgn*280
        path([(door,yy+sgn*40),(door,near+sgn*18)],105,'EarthLight',g)
        fence((x-sx*.53,near),(door-90,near),g); fence((door+90,near),(x+sx*.56,near),g)
        for edge in (-1,1): fence((x+edge*sx*.54,near),(x+edge*sx*.54,y+sgn*sy*.48),g)
        for z in range(3):
            xx=x-sx*.42+z*85
            box('Earth',(xx,yy+sgn*141,4),(59,155,8),g)
            for t in range(7):
                flower(xx+R.uniform(-14,14),yy+sgn*(75+t*25),4,g,R.choice(('PetalGold','PetalIvory','PetalPink')),R.uniform(.75,1.3))
    def trunk_tree(x,y,scale,form,f):
        h=R.uniform(560,990)*scale; rad=R.uniform(21,46)*scale; leanx=R.uniform(-48,48)*scale; leany=R.uniform(-45,45)*scale
        pale=form==2
        bark='PaleBark' if pale else 'Bark'
        b=(x,y,0); mid=(x+leanx*.23,y+leany*.18,h*.57); top=(x+leanx,y+leany,h*.98)
        beam(bark,b,mid,rad*2,f+'/Trunks','Trunk',shape='Cylinder',block=True)
        beam(bark,mid,top,rad*1.12,f+'/Trunks',shape='Cylinder')
        for j in range(3):
            a=R.uniform(0,6.283); ln=R.uniform(65,125)*scale
            beam('Bark',(x,y,24*scale),(x+m.cos(a)*ln,y+m.sin(a)*ln,3),rad*.57,f+'/Trunks',shape='Cylinder')
        if form==1:
            for j in range(6):
                p=j/5; size=(330-230*p)*scale
                sphere(R.choice(('Leaf0','Leaf3','Leaf4')),(x+leanx*p,y+leany*p,h*(.45+.485*p)),(size,size,h*.37),f+'/Canopy',shape='Cone',yaw=R.uniform(0,360),cull=18500)
        else:
            for j in range(8):
                a=j*2.399+R.uniform(-.5,.5); p=R.uniform(.63,.97); r=R.uniform(115,255)*scale*(1.15-p*.48)
                pos=(x+leanx*p+m.cos(a)*r,y+leany*p+m.sin(a)*r,h*p)
                beam(bark,(x+leanx*.43,y+leany*.43,h*(p-.19)),pos,rad*R.uniform(.35,.68),f+'/Trunks',shape='Cylinder')
                sx=R.uniform(185,330)*scale
                sphere(R.choice(('Leaf0','Leaf1','Leaf2','Leaf4','Leaf5') if not pale else ('Leaf1','Leaf2','Leaf5')),pos,(sx,sx*.87,sx*.71),f+'/Canopy',shape='Foliage',yaw=R.uniform(0,360),cull=18500)
    maze_folder=H+'/Hedges'; NX,NY,ds=10,9,420
    ox,oy=2600,-4*ds
    entrance=(0,4); exit_cell=(NX-1,4)
    point=lambda c:(ox+c[0]*ds,oy+c[1]*ds)
    def neighbors(c):
        return [(c[0]+x,c[1]+y) for x,y in [(0,1),(0,-1),(-1,0),(1,0)] if 0<=c[0]+x<NX and 0<=c[1]+y<NY]
    link=lambda a,b:tuple(sorted((a,b)))
    def route(edges):
        q=deque([entrance]); prev={entrance:None}
        while q:
            c=q.popleft()
            if c==exit_cell:
                out=[]
                while c is not None: out.append(c); c=prev[c]
                return out[::-1]
            for n in neighbors(c):
                if n not in prev and link(c,n) in edges: prev[n]=c;q.append(n)
        return []
    for seed in range(531,950):
        rng=random.Random(seed); stack=[entrance]; seen={entrance}; openings=set()
        while stack:
            c=stack[-1]; opts=[n for n in neighbors(c) if n not in seen]
            if not opts: stack.pop();continue
            n=rng.choice(opts); seen.add(n); stack.append(n); openings.add(link(c,n))
        candidates=list(sorted({link(c,n) for c in seen for n in neighbors(c)}-openings)); rng.shuffle(candidates)
        for extra in candidates[:7]: openings.add(extra)
        sol=route(openings)
        if 28<=len(sol)<=58: break
    assert len(seen)==NX*NY and len(sol)>=28
    def hedge(x,y,yaw,idx):
        # The blocking core stays within its leaf envelope. The crown and leaf sprays are nonblocking.
        box('HedgeCore',(x,y,91),(ds+8,112,182),maze_folder,yaw=yaw,block=True)
        a=m.radians(yaw); tx,ty=m.cos(a),m.sin(a)
        for i in range(8):
            pos=(i-3.5)*ds/8
            for side in (-1,1):
                ofs=side*R.uniform(30,52)
                px=x+tx*pos-ty*ofs; py=y+ty*pos+tx*ofs
                sphere(R.choice(('Leaf0','Leaf1','Leaf3','Leaf4')), (px,py,R.uniform(145,188)), (R.uniform(78,108),R.uniform(83,111),R.uniform(99,129)),maze_folder,shape='Shrub',yaw=R.uniform(0,360),cull=12000)
            ofs=R.uniform(-23,23)
            sphere(R.choice(('Leaf1','Leaf4','Leaf5')),(x+tx*pos-ty*ofs,y+ty*pos+tx*ofs,R.uniform(191,211)),(106,99,75),maze_folder,shape='Shrub',yaw=R.uniform(0,360),cull=12000)
    for i in range(NX):
        for j in range(NY):
            c=(i,j);x,y=point(c)
            if (i,j)!=entrance and (i==0 or link(c,(i-1,j)) not in openings): hedge(x-ds/2,y,90,i+j)
            if i==NX-1 and c!=exit_cell: hedge(x+ds/2,y,90,j)
            if j==0 or link(c,(i,j-1)) not in openings: hedge(x,y-ds/2,0,i+j)
            if j==NY-1: hedge(x,y+ds/2,0,i)
    for a,b in sorted(openings):
        aa,bb=point(a),point(b)
        path([aa,bb],184,'EarthLight',H+'/Walkways')
    sign_positions=[]
    for ix,c in enumerate(sol[2:-2]):
        nn=[n for n in neighbors(c) if link(c,n) in openings]
        if len(nn)>2 and len(sign_positions)<8:
            x,y=point(c); sign_positions.append((x+92,y+121))
    def sign(x,y,name,folder,yaw=0):
        box('Timber',(x,y,69),(15,15,138),folder,name)
        box('WornWood',(x,y,137),(11,93,41),folder,name,yaw=yaw)
        box('Oak',(x,y,158),(15,98,5),folder,yaw=yaw)
    for i,(x,y) in enumerate(sign_positions,1): sign(x,y,'Puzzle sign %02d (blank)'%i,H+'/Puzzle markers')
    for side in (-1,1):
        box('Stone',(2395,side*129,122),(72,74,244),H+'/Entrance',block=True)
        box('StonePale',(2395,side*129,248),(93,91,16),H+'/Entrance')
    box('Timber',(2395,0,257),(22,294,33),H+'/Entrance','Hedge maze entrance')
    box('WornWood',(2390,0,255),(11,161,39),H+'/Entrance')
    for i in range(460):
        x=R.uniform(-3350,8450); y=R.uniform(-5150,5150)
        if x>2060 and  abs(y)<2260 and x<6700: continue
        if x>6700 and abs(y)<950: continue
        if x<-2860 and abs(y)<1400: continue
        if nearest(x,y)<130: continue
        trunk_tree(x,y,R.uniform(.56,1.13),R.choices([0,1,2],[5,4,2])[0],T)
    for i in range(105):
        x=R.uniform(-8000,9600); side=R.choice((-1,1)); y=side*R.uniform(4750,6350)
        trunk_tree(x,y,R.uniform(.9,1.27),R.choices([0,1,2],[5,6,2])[0],T+'/Forest edge')
    for i in range(27):
        x=-8120+i*655
        for y in (-6430,6430):
            sphere('Leaf3',(x,y,-85),(R.uniform(950,1740),R.uniform(900,1700),R.uniform(390,980)),F+'/Backdrop',shape='Sphere')
    for i in range(660):
        x=R.uniform(-7580,9200); y=R.uniform(-5300,5300)
        if 2100<x<6630 and abs(y)<2200: continue
        if x<-3000 and abs(y)<1250: continue
        nd=nearest(x,y)
        if nd<55: continue
        if i%7==0:
            s=R.uniform(45,126)
            sphere(R.choice(('Stone','StonePale')),(x,y,s*.16),(s,s*.81,s*.57),T+'/Ground cover',shape='Rock',yaw=R.uniform(0,360),cull=11000)
        else:
            s=R.uniform(68,163)
            sphere(R.choice(('Leaf0','Leaf4','Leaf5')),(x,y,s*.27),(s,s*.83,s*.59),T+'/Ground cover',shape='Shrub',yaw=R.uniform(0,360),cull=9500)
    for i in range(3000):
        x=R.uniform(-7670,9220); y=R.uniform(-5300,5300)
        if 2130<x<6630 and abs(y)<2070: continue
        if x<-2850 and abs(y)<1390 and R.random()<.78: continue
        if nearest(x,y)<12: continue
        s=R.uniform(.62,1.62)
        place('Grass',R.choice(('Grass0','Grass1','Grass2')),(x,y,0),(s,s,s),T+'/Meadow tufts',yaw=R.uniform(0,360),cull=6500)
    for i in range(74):
        x=R.uniform(-2830,2230); y=R.uniform(-2600,2600)
        if nearest(x,y)<65: continue
        a=R.uniform(0,6.283); dx=m.cos(a)*R.uniform(75,230); dy=m.sin(a)*R.uniform(75,230)
        beam('Bark',(x,y,12),(x+dx,y+dy,16),R.uniform(8,30),T+'/Deadwood',shape='Cylinder')
        if i%2==0: beam('Bark',(x+dx*.5,y+dy*.5,14),(x+dx*.55-dy*.38,y+dy*.55+dx*.38,25),9,T+'/Deadwood',shape='Cylinder')
    for i in range(240):
        x=R.uniform(-6700,2340); y=R.uniform(-1330,1170)
        if -120<nearest(x,y)<64:
            s=R.uniform(7,28); sphere(R.choice(('Earth','EarthLight','Stone')), (x,y,5), (s,s*.73,s*.27),F+'/Trail stones',shape='Rock',cull=3800)
    # Clearing: maintained flower borders, old bench, blossom trees and small lantern.
    for y in (-680,660):
        for i in range(13):
            x=R.uniform(7090,9030); trunk_tree(x,y+R.uniform(-136,136),R.uniform(.58,.90),R.choice([0,2]),C+'/Woodland edge')
    for x,y in ((8150,460),(8510,-480),(7720,-420)):
        trunk_tree(x,y,.76,2,C+'/Woodland edge')
    for i in range(145):
        a=R.uniform(0,2*m.pi); rad=R.uniform(.83,1.2)
        x=8030+rad*m.cos(a)*R.uniform(390,730); y=8+rad*m.sin(a)*R.uniform(246,476)
        if x<7930 and abs(y)<149: continue
        flower(x,y,2,C+'/Flower meadow',R.choice(('PetalIvory','PetalPink','PetalViolet','PetalGold')),R.uniform(.7,1.52))
    bx,by=8240,12; bf=C+'/Bench'
    for k in (-1,1):
        y=by+k*66
        box('Iron',(bx-19,y,25),(11,12,50),bf,block=True); box('Iron',(bx+18,y,57),(11,12,114),bf,block=True)
        box('Timber',(bx,y,67),(52,10,9),bf)
    for i in range(5): box('WornWood',(bx-25+i*11,by,49),(9.5,162,6.5),bf,block=True)
    for i in range(3): box('Timber',(bx+24,by,72+i*13),(8,165,10),bf)
    sign(7100,240,'Blank clearing waymarker',C+'/Arrival',yaw=-8)
    for x,y in ((7920,210),(8100,-310)):
        box('Stone',(x,y,23),(33,33,46),C+'/Lanterns')
        box('Oak',(x,y,55),(24,24,16),C+'/Lanterns')
        box('WindowLit',(x,y,70),(20,20,20),C+'/Lanterns')
        box('Iron',(x,y,85),(29,29,8),C+'/Lanterns')
        q=add(u.PointLight,(x,y,83),'Warm path lantern',C+'/Lanterns')
        lc=q.get_component_by_class(u.PointLightComponent); tryprop(lc,'intensity',28.0);tryprop(lc,'attenuation_radius',380.);tryprop(lc,'light_color',linear('FFBD86'))
    sun=add(u.DirectionalLight,(0,0,550),'Low evening sun',S,rot(-26,-13))
    lc=sun.get_component_by_class(u.DirectionalLightComponent)
    for k,v in [('intensity',7.0),('light_color',linear('FFE0B5')),('atmosphere_sun_light',True),('light_source_angle',0.95),('volumetric_scattering_intensity',0.78),('mobility',u.ComponentMobility.MOVABLE)]: tryprop(lc,k,v)
    sky=add(u.SkyLight,(0,0,700),'Evening sky bounce',S)
    sc=sky.get_component_by_class(u.SkyLightComponent)
    for k,v in [('mobility',u.ComponentMobility.MOVABLE),('real_time_capture',True),('intensity',0.78)]: tryprop(sc,k,v)
    add(u.SkyAtmosphere,(0,0,0),'Natural sky atmosphere',S)
    fog=add(u.ExponentialHeightFog,(0,0,-90),'Volumetric valley haze',S)
    fc=fog.get_component_by_class(u.ExponentialHeightFogComponent)
    for k,v in [('fog_density',0.014),('fog_height_falloff',0.27),('fog_max_opacity',0.63),('fog_inscattering_luminance',color('A0A598')),('start_distance',180.)]: tryprop(fc,k,v)
    fc.set_volumetric_fog(True); fc.set_volumetric_fog_distance(13000.0); fc.set_volumetric_fog_extinction_scale(0.7)
    pp=add(u.PostProcessVolume,(0,0,0),'Exposure guardrails',S); tryprop(pp,'unbound',True)
    settings=pp.get_editor_property('settings')
    for k,v in [('override_auto_exposure_min_brightness',True),('override_auto_exposure_max_brightness',True),('auto_exposure_min_brightness',-2.),('auto_exposure_max_brightness',4.),('override_bloom_intensity',True),('bloom_intensity',0.22)]: tryprop(settings,k,v)
    tryprop(pp,'settings',settings)
    add(u.PlayerStart,(-6860,-320,105),'First Person start',G,rot(17))
    facts={'map':MAP,'maze_cells':NX*NY,'maze_openings':len(openings),'maze_dead_ends':sum(sum(link(c,n) in openings for n in neighbors(c))==1 for c in seen),'shortest_route_cells':len(sol),'solution_points':[point(c) for c in sol],'maze_start':point(entrance),'maze_exit':point(exit_cell),'signs':len(sign_positions),'instance_batches':len(batch)}
    with open(os.path.join(P,'Tools','level_layout.json'),'w') as f: json.dump(facts,f,indent=2)
    u.log('MIA_LAYOUT '+str(facts))
    instantiate(batch,mesh,mat)
    assert L.save_current_level()
    E.save_directory(ROOT,only_if_is_dirty=True,recursive=True)
    u.log('MIA_SAVED '+MAP)

def instantiate(batch,mesh,mat):
    cls=make_instancing_class()
    for ix,((folder,shape,skin,block,cull), items) in enumerate(batch.items(),1):
        if cls and len(items)>=3:
            try:
                a=add(cls,(0,0,0),f'{shape} / {skin} ({len(items)})',folder)
                mc=a.get_component_by_class(u.InstancedStaticMeshComponent)
                if not mc: raise RuntimeError('Missing instance component')
                mc.set_static_mesh(mesh[shape]); mc.set_material(0,mat[skin]); mc.set_collision_profile_name('BlockAll' if block else 'NoCollision')
                mc.set_cull_distances(int(cull*.77),cull)
                xf=[u.Transform(location=V(*xyz),rotation=r,scale=V(*scale)) for xyz,scale,r,_ in items]
                mc.add_instances(xf,False,True,False)
                continue
            except Exception as e:
                if 'a' in locals(): A.destroy_actor(a)
                raise RuntimeError(f'Batch {shape}/{skin}: {e}') from e
        for xyz,scale,r,label in items:
            a=add(u.StaticMeshActor,xyz,label or shape+' '+skin,folder,r)
            mc=a.get_component_by_class(u.StaticMeshComponent)
            mc.set_static_mesh(mesh[shape]); mc.set_material(0,mat[skin]); mc.set_collision_profile_name('BlockAll' if block else 'NoCollision')
            a.set_actor_scale3d(V(*scale))

def make_instancing_class():
    path=file_asset('Blueprints','BP_ScatterCluster')
    bp=E.load_asset(path) if E.does_asset_exist(path) else None
    if bp is None:
        fac=u.BlueprintFactory(); fac.set_editor_property('parent_class',u.Actor)
        bp=u.AssetToolsHelpers.get_asset_tools().create_asset('BP_ScatterCluster',ROOT+'/Blueprints',u.Blueprint,fac)
        sys=u.get_engine_subsystem(u.SubobjectDataSubsystem)
        handles=sys.k2_gather_subobject_data_for_blueprint(bp)
        params=u.AddNewSubobjectParams(parent_handle=handles[0],new_class=u.HierarchicalInstancedStaticMeshComponent,blueprint_context=bp)
        handle,reason=sys.add_new_subobject(params)
        if not u.SubobjectDataBlueprintFunctionLibrary.is_handle_valid(handle): raise RuntimeError('HISM: '+str(reason))
        u.BlueprintEditorLibrary.compile_blueprint(bp)
        E.save_loaded_asset(bp,False)
    return bp.generated_class()

try:
    build()
except Exception:
    u.log_error(traceback.format_exc())
    raise
