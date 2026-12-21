import unreal as u
E=u.EditorAssetLibrary
M=u.MaterialEditingLibrary
root='/Game/RememberMia/TreeStudy/LeafMaterials'
tones={'beech':(.115,.159,.048),'birch':(.111,.177,.054),'spruce':(.041,.084,.038),'pine':(.06,.100,.042),'fern':(.082,.126,.041),'grass':(.095,.12,.038),'shrub':(.075,.131,.045)}
count=0
for p in E.list_assets(root,True,False):
 a=E.load_asset(p)
 n=a.get_name()
 if not n.endswith(('_geometry','_understory')):continue
 k=n.split('_')[1]
 if k not in tones:continue
 old=M.get_material_property_input_node(a,u.MaterialProperty.MP_BASE_COLOR)
 t=M.create_material_expression(a,u.MaterialExpressionConstant3Vector,-450,350)
 t.set_editor_property('constant',u.LinearColor(*tones[k],1))
 b=M.create_material_expression(a,u.MaterialExpressionLinearInterpolate,-180,350)
 b.set_editor_property('const_alpha',.62)
 out='RGB' if isinstance(old,u.MaterialExpressionTextureSample) else ''
 assert M.connect_material_expressions(old,out,b,'A')
 assert M.connect_material_expressions(t,'',b,'B')
 assert M.connect_material_property(b,'',u.MaterialProperty.MP_BASE_COLOR)
 M.recompile_material(a)
 assert E.save_loaded_asset(a,False)
 count+=1
assert count==7,count
u.log('TREES_COLOR_SAVED '+str(count))
