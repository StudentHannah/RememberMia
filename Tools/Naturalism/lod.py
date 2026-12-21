import unreal as u,json,os
E=u.EditorAssetLibrary
S=u.get_editor_subsystem(u.StaticMeshEditorSubsystem) or u.get_default_object(u.StaticMeshEditorSubsystem)
BASE='/Game/RememberMia/Naturalism'
stats={}
for p in E.list_assets(BASE,True,False):
    if '/Meshes/SM_Leaves_' not in p and '/Meshes/SM_HedgeSide_' not in p and not ('/Plants/' in p and '/StaticMeshes/' in p):continue
    a=E.load_asset(p)
    if not isinstance(a,u.StaticMesh):continue
    if '_tiny_' in p or '_tall_' in p:continue
    opts=u.StaticMeshReductionOptions()
    opts.set_editor_property('auto_compute_lod_screen_size',False)
    siz=(1.,.22,.085,.029) if 'HedgeSide' in p else (1.,.13,.052,.017)
    opts.set_editor_property('reduction_settings',[u.StaticMeshReductionSettings(percent_triangles=i,screen_size=z) for i,z in zip((1.,.44,.19,.075),siz)])
    n=S.set_lods(a,opts)
    if n>=3:
        assert E.save_loaded_asset(a,False)
        stats[a.get_name()]=n
assert len(stats)>=10,stats
with open(os.path.join(os.path.dirname(__file__),'LOD.json'),'w') as f:json.dump(stats,f,indent=2)
u.log('NATURE_LOD_SAVED '+str(stats))
