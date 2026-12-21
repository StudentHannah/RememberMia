import os, unreal as u
E=u.EditorAssetLibrary
L=u.get_editor_subsystem(u.LevelEditorSubsystem)
BASE='/Game/RememberMia'
SRC=BASE+'/Maps/L_RememberMia'
DEST=SRC+'_Natur'
if not E.does_asset_exist(DEST):
    assert E.duplicate_asset(SRC,DEST),'map duplication'
assert L.load_level(DEST)
a=u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()
u.log('NATURE_PILOT_ACTORS '+str(len(a)))
assert len(a)>100
D=BASE+'/Naturalism/Plants'
for name in ['fern_02','grass_medium_01','shrub_04']:
    path=os.path.join(os.path.dirname(__file__),name,name+'.gltf')
    t=u.AssetImportTask(); t.filename=path;t.destination_path=D+'/'+name;t.automated=True;t.save=True;t.replace_existing=False
    u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
    for ap in E.list_assets(t.destination_path,True,False):
        aa=E.load_asset(ap)
        if isinstance(aa,u.StaticMesh):u.log('NATURE_MESH '+str((ap,aa.get_bounding_box())))
u.log('NATURE_PILOT_OK')
