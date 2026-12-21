"""Use native masked, two-sided Unreal materials for leaf atlases."""
import unreal as u,json,os
E=u.EditorAssetLibrary
M=u.MaterialEditingLibrary
T=u.AssetToolsHelpers.get_asset_tools()
MP=u.MaterialProperty
ROOT='/Game/RememberMia/TreeStudy'
def prop(o,k,v):o.set_editor_property(k,v)
def make(path,name,diff,normal):
    d=E.load_asset(diff)
    nm=E.load_asset(normal)
    assert d and nm,name
    prop(d,'compression_no_alpha',False)
    E.save_loaded_asset(d,True)
    p=path+'/'+name
    m=E.load_asset(p) if E.does_asset_exist(p) else T.create_asset(name,path,u.Material,u.MaterialFactoryNew())
    M.delete_all_material_expressions(m)
    prop(m,'blend_mode',u.BlendMode.BLEND_MASKED)
    prop(m,'opacity_mask_clip_value',.48)
    prop(m,'two_sided',True)
    prop(m,'shading_model',u.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE)
    def node(cls,x,y,**attrs):
        x1=M.create_material_expression(m,cls,x,y)
        for k,v in attrs.items():prop(x1,k,v)
        return x1
    ta=node(u.MaterialExpressionTextureSample,-510,-220,texture=d)
    no=node(u.MaterialExpressionTextureSample,-510,400,texture=nm,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    b=node(u.MaterialExpressionMultiply,-290,-210,const_b=1.05)
    ss=node(u.MaterialExpressionMultiply,-160,80,const_b=.63)
    ro=node(u.MaterialExpressionConstant,-155,590,r=.82)
    assert M.connect_material_expressions(ta,'RGB',b,'A')
    assert M.connect_material_expressions(b,'',ss,'A')
    assert M.connect_material_property(b,'',MP.MP_BASE_COLOR)
    assert M.connect_material_property(ta,'A',MP.MP_OPACITY_MASK)
    assert M.connect_material_property(no,'RGB',MP.MP_NORMAL)
    assert M.connect_material_property(ss,'',MP.MP_SUBSURFACE_COLOR)
    assert M.connect_material_property(ro,'',MP.MP_ROUGHNESS)
    M.set_material_usage(m,u.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
    M.recompile_material(m)
    assert E.save_loaded_asset(m,False)
    return m
d=json.load(open(os.path.join(os.path.dirname(__file__),'imported_trees.json')))
mapped=0
for k,p in d.items():
    sm=E.load_asset(p)
    parts=k.replace('-','_')
    for idx,slot in enumerate(sm.get_editor_property('static_materials')):
        mi=slot.get_editor_property('material_interface')
        if not mi:continue
        n=mi.get_name()
        if 'needles_' not in n and 'leaves_' not in n:continue
        lod=n.rsplit('lod',1)[-1]
        assert lod in ('1','2'),n
        tx=E.list_assets(ROOT+'/'+parts+'/detail_'+lod,True,False)
        prefix=n.rsplit('_lod',1)[0]
        color=next(x for x in tx if '/Textures/' in x and '/' + prefix+'_color' in x)
        norm=next(x for x in tx if '/Textures/' in x and '/' + prefix+'_normal' in x)
        mm=make(ROOT+'/LeafMaterials','M_'+prefix+'_mask_'+lod,color,norm)
        sm.set_material(idx,mm)
        mapped+=1
        u.log('TREES_MASK_SLOT '+str((k,idx,n,mm.get_name())))
    assert E.save_loaded_asset(sm,False)
assert mapped==8,mapped
u.log('TREES_MASK_SAVED '+str(mapped))

