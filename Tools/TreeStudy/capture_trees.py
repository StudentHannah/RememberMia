import unreal as u,time,traceback,os
E=u.get_editor_subsystem(u.UnrealEditorSubsystem)
L=u.get_editor_subsystem(u.LevelEditorSubsystem)
A=u.get_editor_subsystem(u.EditorActorSubsystem)
root='/Game/RememberMia/Maps/L_RememberMia_Wald'
out=os.path.normpath(os.path.join(os.path.dirname(__file__),'..','..','Previews'))
state={'t':time.monotonic()+7,'i':0,'stage':0}
views=[('RememberMia_Wald_Buchen',(-1500,-890,172),(-4,16)),('RememberMia_Wald_Fichten',(1160,455,172),(5,-24)),('RememberMia_Wald_Lichtung',(7910,75,170),(-3,-8))]
def start():
    state['cb']=u.register_slate_post_tick_callback(tick)
def tick(delta):
    now=time.monotonic()
    try:
        if now<state['t']:return
        if state['stage']==0:
            assert L.load_level(root)
            state['stage']=1;state['t']=now+7;return
        if state['stage']==1:
            w=E.get_editor_world()
            rt=u.RenderingLibrary.create_render_target2d(w,1440,810,u.TextureRenderTargetFormat.RTF_RGBA8)
            a=A.spawn_actor_from_class(u.SceneCapture2D,u.Vector(0,0,250))
            c=a.get_component_by_class(u.SceneCaptureComponent2D)
            c.set_editor_property('texture_target',rt)
            c.set_editor_property('capture_source',u.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
            c.set_editor_property('fov_angle',88.0)
            c.set_editor_property('capture_every_frame',True)
            state.update(w=w,a=a,c=c,rt=rt,stage=2);return
        if state['i']>=len(views):
            A.destroy_actor(state['a'])
            E.set_level_viewport_camera_info(u.Vector(-6810,-330,176),u.Rotator(pitch=-1,yaw=17))
            u.unregister_slate_post_tick_callback(state['cb'])
            u.log('TREES_SCREENSHOTS_DONE');return
        name,p,r=views[state['i']]
        if state['stage']==2:
            state['a'].set_actor_location_and_rotation(u.Vector(*p),u.Rotator(pitch=r[0],yaw=r[1]),False,True)
            state['t']=now+3.0;state['stage']=3;return
        u.RenderingLibrary.export_render_target(state['w'],state['rt'],out,name+'.png')
        u.log('TREES_CAPTURE '+name)
        state['i']+=1;state['stage']=2;state['t']=now+.5
    except Exception:
        u.log_error(traceback.format_exc())
        if state.get('a'):A.destroy_actor(state['a'])
        u.unregister_slate_post_tick_callback(state['cb'])

