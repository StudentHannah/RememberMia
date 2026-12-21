import unreal as u
E=u.EditorAssetLibrary
L=u.get_editor_subsystem(u.LevelEditorSubsystem)
A=u.get_editor_subsystem(u.EditorActorSubsystem)
root='/Game/RememberMia'
assert L.load_level(root+'/Maps/L_RememberMia_Wald')
prefix={'european_beech':'beech_leaves','silver_birch':'birch_leaves','norway_spruce':'spruce_needles','scots_pine':'pine_needles'}
count=0
for a in A.get_all_level_actors():
 if not str(a.get_folder_path()).startswith('09 Tree Canopy'):continue
 c=a.get_component_by_class(u.InstancedStaticMeshComponent)
 if not c:continue
 sm=c.get_editor_property('static_mesh')
 n=sm.get_name()
 species=next(k for k in prefix if k in n)
 b=E.load_asset(root+'/Naturalism/Materials/M_'+('PaleBark' if species=='silver_birch' else 'Bark'))
 f=E.load_asset(root+'/TreeStudy/LeafMaterials/M_'+prefix[species]+'_geometry')
 for i,slot in enumerate(sm.get_editor_property('static_materials')):
  name=str(slot.get_editor_property('material_slot_name'))
  mi=slot.get_editor_property('material_interface')
  if ('leaves' in name or 'needles' in name or mi and mi.get_name().endswith('_geometry')):
   c.set_material(i,f)
  else:c.set_material(i,b)
 count+=c.get_instance_count()
assert count==529,count
assert L.save_current_level()
u.log('TREES_OVERRIDE_SAVED '+str(count))
