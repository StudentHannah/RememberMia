import unreal as u
E=u.EditorAssetLibrary
r='/Game/Input'
a=E.load_asset(r+'/Actions/IA_MouseLook')
c=E.load_asset(r+'/IMC_MouseLook')
m=c.get_editor_property('default_key_mappings')
old=list(m.get_editor_property('mappings'))
assert len(old)==1 and old[0].get_editor_property('key').export_text()=='Mouse2D'
assert a==old[0].get_editor_property('action')
new=[]
for axis in ('X','Y'):
 k=u.Key(); k.import_text('Mouse'+axis)
 mm=u.EnhancedActionKeyMapping()
 mm.set_editor_property('action',a);mm.set_editor_property('key',k)
 mods=[]
 if axis=='Y':
  s=u.new_object(u.InputModifierSwizzleAxis,outer=c,name='Mia_MouseYToPitch')
  s.set_editor_property('order',u.InputAxisSwizzle.YXZ);mods.append(s)
 g=u.new_object(u.InputModifierScalar,outer=c,name='Mia_MouseGain'+axis)
 g.set_editor_property('scalar',u.Vector(.70,-.70,1.0));mods.append(g)
 mm.set_editor_property('modifiers',mods)
 new.append(mm)
m.set_editor_property('mappings',new)
c.set_editor_property('default_key_mappings',m)
assert E.save_loaded_asset(c,False)
u.log('MIA_MOUSE_AXES_SAVED MouseX.70 MouseY-.70')

