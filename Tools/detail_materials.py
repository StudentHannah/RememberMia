"""CC0 texture/normal detail for the environment's main surfaces."""
import os, glob, unreal as u
ROOT='/Game/RememberMia'
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E=u.EditorAssetLibrary
M=u.MaterialEditingLibrary
def tex(name):
    key=ROOT+'/Textures/'+name
    if not E.does_asset_exist(key):
        files=glob.glob(os.path.join(P,'Tools','TextureSources',name+'.*'))
        if not files: raise RuntimeError('No source for '+name)
        t=u.AssetImportTask();t.filename=files[0];t.destination_path=ROOT+'/Textures';t.destination_name=name;t.automated=True;t.save=True
        u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
    a=E.load_asset(key)
    if a is None: raise RuntimeError('Texture not imported '+key)
    if name.endswith('_Normal'):
        a.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_NORMALMAP)
        a.set_editor_property('srgb',False)
        E.save_loaded_asset(a,False)
    return a
def node(a,cl,x,y,**attrs):
    o=M.create_material_expression(a,cl,x,y)
    for k,v in attrs.items(): o.set_editor_property(k,v)
    return o
def apply(name,asset,blend,tiling,world=False):
    a=E.load_asset(ROOT+'/Materials/M_'+name)
    if not a: raise RuntimeError('No material '+name)
    d=tex('T_'+asset+'_BaseColor'); n=tex('T_'+asset+'_Normal')
    default=M.get_material_property_input_node(a,u.MaterialProperty.MP_BASE_COLOR)
    if default is None: raise RuntimeError('Material lacks base color '+name)
    if not M.get_material_property_input_node(a,u.MaterialProperty.MP_NORMAL):
        a.modify()
        if world:
            p=node(a,u.MaterialExpressionWorldPosition,-1100,500)
            mask=node(a,u.MaterialExpressionComponentMask,-900,500,r=True,g=True)
            freq=node(a,u.MaterialExpressionMultiply,-700,500,const_b=1.0/tiling)
            M.connect_material_expressions(p,'',mask,'Input')
            M.connect_material_expressions(mask,'',freq,'A')
            uv=freq
        else:
            uv=node(a,u.MaterialExpressionTextureCoordinate,-1000,500,u_tiling=tiling,v_tiling=tiling)
        dnode=node(a,u.MaterialExpressionTextureSample,-510,400,texture=d)
        nnode=node(a,u.MaterialExpressionTextureSample,-510,690,texture=n,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_NORMAL)
        mix=node(a,u.MaterialExpressionLinearInterpolate,-180,240,const_alpha=blend)
        assert M.connect_material_expressions(default,'',mix,'A')
        assert M.connect_material_expressions(dnode,'RGB',mix,'B')
        assert M.connect_material_expressions(uv,'',dnode,'UVs')
        assert M.connect_material_expressions(uv,'',nnode,'UVs')
        assert M.connect_material_property(mix,'',u.MaterialProperty.MP_BASE_COLOR)
        assert M.connect_material_property(nnode,'RGB',u.MaterialProperty.MP_NORMAL)
        M.recompile_material(a);E.save_loaded_asset(a,False)
for mat,src,k,t,w in [
 ('Earth','forest_floor',.81,265.,True),('EarthLight','forest_floor',.72,265.,True),
 ('Litter','forest_floor',.89,202.,True),('Ruts','forest_floor',.48,265.,True),
 ('Clay','clay_roof_tiles',.78,1.7,False),('ClayShade','clay_roof_tiles',.63,1.7,False),
 ('Oak','wood_planks',.68,1.25,False),('Timber','wood_planks',.65,1.27,False),('WornWood','wood_planks',.76,1.27,False),
 *[(s,'plastered_wall',.40,2.4,False) for s in ('PlasterCream','PlasterSage','PlasterRose','PlasterWarm')]
]: apply(mat,src,k,t,w)
u.log('MIA_MATERIALS CC0 surfaces saved')

L=u.get_editor_subsystem(u.LevelEditorSubsystem)
A=u.get_editor_subsystem(u.EditorActorSubsystem)
assert L.load_level(ROOT+'/Maps/L_RememberMia')
fog=next(a for a in A.get_all_level_actors() if isinstance(a,u.ExponentialHeightFog))
fc=fog.get_component_by_class(u.ExponentialHeightFogComponent)
fog.modify();fc.modify()
fc.set_volumetric_fog(True)
fc.set_volumetric_fog_distance(13000.0)
fc.set_volumetric_fog_extinction_scale(0.7)
fc.set_volumetric_fog_scattering_distribution(0.35)
fc.set_editor_property("fog_inscattering_luminance",u.LinearColor(0.21,0.25,0.24,1))
sun=next(a for a in A.get_all_level_actors() if isinstance(a,u.DirectionalLight))
sun.modify();lc=sun.get_component_by_class(u.DirectionalLightComponent);lc.modify()
lc.set_light_source_angle(.95)
assert L.save_current_level(),'Lighting pass save failed'
u.log('MIA_LIGHTING_SAVED volumetric fog and sun')
