import unreal as u
for c in [u.Actor,u.LevelEditorSubsystem,u.SubobjectDataSubsystem,u.StaticMeshEditorSubsystem,u.UnrealEditorSubsystem,u.InstancedFoliageActor,u.EditorActorSubsystem]:
 u.log('MIA_PROBE '+c.__name__+' '+str([n for n in dir(c) if any(s in n for s in ('component','level','play','subobject','collision','instance','view','spawn'))]))
u.log('MIA_GEOMETRY '+str([n for n in dir(u) if 'GeometryScript' in n and ('Primitive' in n or 'Asset' in n)]))
