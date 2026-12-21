import unreal as u
E=u.EditorAssetLibrary
L=u.get_editor_subsystem(u.LevelEditorSubsystem)
A=u.get_editor_subsystem(u.EditorActorSubsystem)
M=u.MaterialEditingLibrary
T=u.AssetToolsHelpers.get_asset_tools()
B='/Game/RememberMia'
R=B+'/TreeStudy'
assert L.load_level(B+'/Maps/L_RememberMia_Wald')
actors=A.get_all_level_actors()
for a in actors:
    if str(a.get_folder_path())=='09 Tree Canopy/Evening fill':
        a.get_component_by_class(u.PointLightComponent).set_editor_property('intensity',330.0)
MP=u.MaterialProperty
DM={}
for key,opt in [('fern_02','fern_02_diff'),('grass_medium_01','grass_medium_01_diff'),('shrub_04','shrub_04_diff')]:
    p=R+'/LeafMaterials/M_'+key+'_understory'
    texture=next(p for p in E.list_assets(B+'/Naturalism/Plants/'+key,True,False) if '/Textures/' in p and opt in p)
    tex=E.load_asset(texture)
    d=E.load_asset(p) if E.does_asset_exist(p) else T.create_asset('M_'+key+'_understory',R+'/LeafMaterials',u.Material,u.MaterialFactoryNew())
    M.delete_all_material_expressions(d)
    d.set_editor_property('two_sided',True)
    if '_alpha' in texture:
        d.set_editor_property('blend_mode',u.BlendMode.BLEND_MASKED)
        d.set_editor_property('opacity_mask_clip_value',.48)
    sample=M.create_material_expression(d,u.MaterialExpressionTextureSample,-510,-220);sample.set_editor_property('texture',tex)
    rough=M.create_material_expression(d,u.MaterialExpressionConstant,-155,350);rough.set_editor_property('r',.85)
    assert M.connect_material_property(sample,'RGB',MP.MP_BASE_COLOR)
    assert M.connect_material_property(rough,'',MP.MP_ROUGHNESS)
    if '_alpha' in texture:assert M.connect_material_property(sample,'A',MP.MP_OPACITY_MASK)
    M.set_material_usage(d,u.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    M.recompile_material(d);assert E.save_loaded_asset(d,False)
    DM[key]=d
done=set()
for a in actors:
    for c in a.get_components_by_class(u.InstancedStaticMeshComponent):
        for i in range(c.get_num_materials()):
            mt=c.get_material(i)
            if not mt:continue
            v=mt.get_name()
            if v in DM:c.set_material(i,DM[v]);continue
            if isinstance(mt,u.Material) and mt.get_path_name().startswith(B) and mt.get_path_name() not in done:
                M.set_material_usage(mt,u.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
                E.save_loaded_asset(mt,True)
                done.add(mt.get_path_name())
assert L.save_current_level()
u.log('TREES_TONING_SAVED '+str(len(done)))

