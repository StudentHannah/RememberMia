import unreal as u,json,os
E=u.EditorAssetLibrary
M=u.MaterialEditingLibrary
T=u.AssetToolsHelpers.get_asset_tools()
P=os.path.dirname(__file__)
root='/Game/RememberMia/TreeStudy'
d=json.load(open(os.path.join(P,'imported_trees.json')))
bark={k:E.load_asset('/Game/RememberMia/Naturalism/Materials/M_'+('PaleBark' if k=='silver-birch' else 'Bark')) for k in d}
n=0
for k,p in d.items():
    sm=E.load_asset(p)
    for i,slot in enumerate(sm.get_editor_property('static_materials')):
        mi=slot.get_editor_property('material_interface')
        if not mi:continue
        name=mi.get_name()
        if 'mask_' not in name:
            sm.set_material(i,bark[k])
            continue
        level=name[-1]
        fname=k.replace('-','_')+'_'+level+'_opacity'
        dest=root+'/LeafMasks'
        target=dest+'/'+fname
        if not E.does_asset_exist(target):
            t=u.AssetImportTask()
            t.filename=os.path.join(P,k,fname+'.png');t.destination_path=dest
            t.automated=True;t.save=False
            T.import_asset_tasks([t])
        tx=E.load_asset(target)
        assert tx,fname
        tx.set_editor_property('srgb',False)
        tx.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_MASKS)
        tx.set_editor_property('never_stream',True)
        assert E.save_loaded_asset(tx,False)
        s=M.create_material_expression(mi,u.MaterialExpressionTextureSample,-510,130)
        s.set_editor_property('texture',tx)
        s.set_editor_property('sampler_type',u.MaterialSamplerType.SAMPLERTYPE_MASKS)
        assert M.connect_material_property(s,'R',u.MaterialProperty.MP_OPACITY_MASK)
        M.recompile_material(mi)
        assert E.save_loaded_asset(mi,False)
        n+=1
    assert E.save_loaded_asset(sm,False)
assert n==8,n
u.log('TREES_OPACITY_SAVED '+str(n))
