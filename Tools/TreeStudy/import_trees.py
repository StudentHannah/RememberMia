"""Import assembled game-ready tree models and make a separate level copy."""
import unreal as u,os,json
BASE='/Game/RememberMia'
TREE=BASE+'/TreeStudy'
F=os.path.dirname(__file__)
E=u.EditorAssetLibrary
S=u.get_editor_subsystem(u.StaticMeshEditorSubsystem) or u.get_default_object(u.StaticMeshEditorSubsystem)
T=u.AssetToolsHelpers.get_asset_tools()
species=['european-beech','silver-birch','norway-spruce','scots-pine']
out={}
for name in species:
    key=name.replace('-','_')
    views=[]
    for level in (1,2):
        dest=TREE+'/'+key+'/detail_'+str(level)
        arr=[]
        if E.does_directory_exist(dest):
            arr=[a for p in E.list_assets(dest,True,False) if isinstance(a:=E.load_asset(p),u.StaticMesh)]
        if not arr:
            task=u.AssetImportTask()
            task.filename=os.path.join(F,name,key+'_'+str(level)+'.glb')
            assert os.path.isfile(task.filename),task.filename
            task.destination_path=dest
            task.automated=True
            task.save=True
            T.import_asset_tasks([task])
            arr=[a for p in E.list_assets(dest,True,False) if isinstance(a:=E.load_asset(p),u.StaticMesh)]
        assert len(arr)==1,(name,level,len(arr))
        sm=arr[0]
        views.append(sm)
        u.log('TREES_IMPORT '+str((name,level,sm.get_bounding_box(),len(sm.static_materials),S.get_lod_count(sm))))
    hi,low=views
    # Retain the supplied second model's culled canopy, UVs and material slots for distance.
    ilod=S.set_lod_from_static_mesh(hi,1,low,0,False)
    assert ilod==1,(name,ilod)
    assert S.set_lod_screen_sizes(hi,[1.0,0.22]),name
    assert E.save_loaded_asset(hi,False),name
    out[name]=hi.get_path_name()
dest=BASE+'/Maps/L_RememberMia_Wald'
if not E.does_asset_exist(dest):
    dupe=E.duplicate_asset(BASE+'/Maps/L_RememberMia_Natur',dest)
    assert dupe and E.save_loaded_asset(dupe,False)
with open(os.path.join(F,'imported_trees.json'),'w') as f:json.dump(out,f,indent=2)
u.log('TREES_IMPORT_OK '+str(out))

