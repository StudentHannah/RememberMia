import unreal as u,json,os
E=u.EditorAssetLibrary
root='/Game/Input'
out={}
assets={name:E.load_asset(root+'/Actions/'+name) for name in ('IA_MouseLook','IA_Look','IA_Move')}
for ctxt in ('IMC_Default','IMC_MouseLook'):
    a=E.load_asset(root+'/'+ctxt)
    mappings=a.get_editor_property('default_key_mappings').get_editor_property('mappings')
    out[ctxt]=[{'action':m.get_editor_property('action').get_name(),'key':str(m.get_editor_property('key')),'modifiers':[i.get_class().get_name() for i in m.get_editor_property('modifiers')]} for m in mappings]
mouse=assets['IA_MouseLook']
assert mouse
assert any(m['action']=='IA_MouseLook' for c in out for m in out[c]),out
assert not any(m['action']=='IA_Look' and 'Mouse' in m['key'] for c in out for m in out[c]),out
existing=list(mouse.get_editor_property('modifiers'))
out['previous_mouse_action_modifiers']=[i.get_class().get_name() for i in existing]
match=next((x for x in existing if x.get_name()=='RememberMia_MouseSensitivity'),None)
if not match:
    match=u.new_object(u.InputModifierScalar,outer=mouse,name='RememberMia_MouseSensitivity')
    existing.append(match)
match.set_editor_property('scalar',u.Vector(.42,.42,1))
mouse.set_editor_property('modifiers',existing)
assert E.save_loaded_asset(mouse,False)
out['new_mouse_scale']=[match.scalar.x,match.scalar.y,match.scalar.z]
assert all(abs(v-.42)<.001 for v in out['new_mouse_scale'][:2])
with open(os.path.join(os.path.dirname(__file__),'mouse_settings.json'),'w') as f:json.dump(out,f,indent=2)
u.log('MIA_CONTROLS_SAVED '+str(out))

