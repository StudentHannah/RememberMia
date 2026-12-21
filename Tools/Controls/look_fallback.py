import unreal as u,json,os
E=u.EditorAssetLibrary
root='/Game/Input'
look=E.load_asset(root+'/Actions/IA_Look')
mouse=E.load_asset(root+'/Actions/IA_MouseLook')
ctx=E.load_asset(root+'/IMC_Default')
assert look and mouse and ctx
def getmap(a):return a.get_editor_property('default_key_mappings')
def key(name):
    k=u.Key()
    k.import_text(name)
    return k
current=getmap(ctx)
maps=list(current.get_editor_property('mappings'))
def kk(z):return z.get_editor_property('key').export_text()
existing={kk(z) for z in maps}
add=[]
for name,axis,sign in [('Q','X',-1),('E','X',1),('PageUp','Y',-1),('PageDown','Y',1)]:
    k=key(name)
    st=k.export_text()
    assert name.lower() in st.lower(),(name,st)
    assert st not in existing,(name,existing)
    a=u.EnhancedActionKeyMapping()
    a.set_editor_property('action',look)
    a.set_editor_property('key',k)
    s=u.new_object(u.InputModifierScalar,outer=ctx,name='RememberMia_Turn_'+name)
    s.set_editor_property('scalar',u.Vector(1.45*sign,1.45*sign,1))
    mod=[]
    if axis=='Y':
        sw=u.new_object(u.InputModifierSwizzleAxis,outer=ctx,name='RememberMia_Y_'+name)
        sw.set_editor_property('order',u.InputAxisSwizzle.YXZ)
        mod.append(sw)
    mod.append(s)
    a.set_editor_property('modifiers',mod)
    maps.append(a)
    add.append(st)
current.set_editor_property('mappings',maps)
ctx.set_editor_property('default_key_mappings',current)
assert E.save_loaded_asset(ctx,False)
out={'new_keys':add,'all':[(kk(x),x.get_editor_property('action').get_name()) for x in getmap(ctx).get_editor_property('mappings')]}
with open(os.path.join(os.path.dirname(__file__),'look_fallback.json'),'w') as f:json.dump(out,f,indent=2)
u.log('MIA_LOOK_KEYS_SAVED '+str(out))

