import unreal as u,json,os
E=u.EditorAssetLibrary
L=u.get_editor_subsystem(u.LevelEditorSubsystem)
A=u.get_editor_subsystem(u.EditorActorSubsystem)
S=u.get_editor_subsystem(u.StaticMeshEditorSubsystem) or u.get_default_object(u.StaticMeshEditorSubsystem)
M=u.MaterialEditingLibrary
T=u.AssetToolsHelpers.get_asset_tools()
P=os.path.dirname(__file__)
B='/Game/RememberMia'
R=B+'/TreeStudy'
d=json.load(open(os.path.join(P,'imported_trees.json')))
replace={}
for name,old in d.items():
    key=name.replace('-','_')
    folder=R+'/'+key+'/geometric'
    arr=[a for p in E.list_assets(folder,True,False) if isinstance(a:=E.load_asset(p),u.StaticMesh)] if E.does_directory_exist(folder) else []
    if not arr:
        t=u.AssetImportTask();t.filename=os.path.join(P,name,key+'_cut.glb')
        t.destination_path=folder;t.automated=True;t.save=True
        T.import_asset_tasks([t])
        arr=[a for p in E.list_assets(folder,True,False) if isinstance(a:=E.load_asset(p),u.StaticMesh)]
    assert len(arr)==1,(name,len(arr))
    sm=arr[0]
    ns=S.get_nanite_settings(sm)
    ns.set_editor_property('enabled',False)
    S.set_nanite_settings(sm,ns,True)
    targets=E.list_assets(folder,True,False)
    for i,slot in enumerate(sm.get_editor_property('static_materials')):
        mi=slot.get_editor_property('material_interface')
        if not mi:continue
        n=mi.get_name()
        if 'needles_' not in n and 'leaves_' not in n:
            sm.set_material(i,E.load_asset(B+'/Naturalism/Materials/M_'+('PaleBark' if name=='silver-birch' else 'Bark')))
            continue
        base=n.split('_lod')[0]
        tx=E.load_asset(next(x for x in targets if '/Textures/' in x and '/' + base+'_color' in x))
        path=R+'/LeafMaterials/M_'+base+'_geometry'
        m=E.load_asset(path) if E.does_asset_exist(path) else T.create_asset('M_'+base+'_geometry',R+'/LeafMaterials',u.Material,u.MaterialFactoryNew())
        M.delete_all_material_expressions(m)
        m.set_editor_property('two_sided',True)
        m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE)
        ta=M.create_material_expression(m,u.MaterialExpressionTextureSample,-510,-220);ta.set_editor_property('texture',tx)
        b=M.create_material_expression(m,u.MaterialExpressionMultiply,-290,-210);b.set_editor_property('const_b',1.22)
        ss=M.create_material_expression(m,u.MaterialExpressionMultiply,-175,50);ss.set_editor_property('const_b',.65)
        rough=M.create_material_expression(m,u.MaterialExpressionConstant,-155,350);rough.set_editor_property('r',.83)
        MP=u.MaterialProperty
        assert M.connect_material_expressions(ta,'RGB',b,'A')
        assert M.connect_material_expressions(b,'',ss,'A')
        assert M.connect_material_property(b,'',MP.MP_BASE_COLOR)
        assert M.connect_material_property(ss,'',MP.MP_SUBSURFACE_COLOR)
        assert M.connect_material_property(rough,'',MP.MP_ROUGHNESS)
        M.set_material_usage(m,u.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        M.recompile_material(m);assert E.save_loaded_asset(m,False)
        sm.set_material(i,m)
    opt=u.StaticMeshReductionOptions()
    opt.set_editor_property('auto_compute_lod_screen_size',False)
    opt.set_editor_property('reduction_settings',[u.StaticMeshReductionSettings(percent_triangles=i,screen_size=z) for i,z in zip((1.,.34,.12,.045),(1.,.26,.105,.04))])
    assert S.set_lods(sm,opt)>=3
    assert E.save_loaded_asset(sm,False)
    replace[old]=sm
assert L.load_level(B+'/Maps/L_RememberMia_Wald')
replaced=0
for a in A.get_all_level_actors():
    if not str(a.get_folder_path()).startswith('09 Tree Canopy'):continue
    c=a.get_component_by_class(u.InstancedStaticMeshComponent)
    x=c.get_editor_property('static_mesh')
    sm=replace[x.get_path_name()]
    c.set_static_mesh(sm)
    # The original models are preserved for reference. Trees still use the invisible original collision trunks.
    c.set_collision_profile_name('NoCollision')
    replaced+=c.get_instance_count()
assert replaced==529,replaced
assert L.save_current_level()
u.log('TREES_GEOMETRY_SAVED '+str(replaced))

