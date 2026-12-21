import unreal as u
E=u.EditorAssetLibrary
M=u.MaterialEditingLibrary
root='/Game/RememberMia/TreeStudy'
count=0
for p in E.list_assets(root,True,False):
    if '/Materials/' not in p:continue
    a=E.load_asset(p)
    if not isinstance(a,u.Material):continue
    M.set_material_usage(a,u.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    assert E.save_loaded_asset(a,False),p
    count+=1
assert count>=12,count
u.log('TREES_MATERIAL_FLAGS_SAVED '+str(count))
