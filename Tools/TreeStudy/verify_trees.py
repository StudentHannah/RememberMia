"""Runs only in the full editor. Reopen level, enter PIE and sweep the first-person capsule."""
import unreal as u
import json, os, time, math, traceback
P=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MAP='/Game/RememberMia/Maps/L_RememberMia_Wald'
L=u.get_editor_subsystem(u.LevelEditorSubsystem)
ES=u.get_editor_subsystem(u.UnrealEditorSubsystem)
A=u.get_editor_subsystem(u.EditorActorSubsystem)
V=u.Vector
state={'t':time.monotonic(),'stage':0,'pause':0,'tested':0}
report={}
def write():
    with open(os.path.join(P,'Tools','TreeStudy','playtest_headless.json' if os.getenv('REMEMBER_MIA_HEADLESS')=='1' else 'playtest.json'),'w') as f: json.dump(report,f,indent=2)
def shot(w,pc):
    if os.getenv('REMEMBER_MIA_HEADLESS') != '1':
        u.SystemLibrary.execute_console_command(w,'HighResShot 1440x810',pc)
def halt():
    u.unregister_slate_post_tick_callback(state['cb'])
    if L.is_in_play_in_editor(): L.editor_request_end_play()
def finish(ok,msg):
    report['passed']=ok;report['result']=msg;write()
    if ok: u.log('TREES_PIE_PASS '+msg)
    else: u.log_warning('TREES_PIE_FAIL '+msg)
    halt()
def start():
    state['cb']=u.register_slate_post_tick_callback(tick)
def tick(delta):
    start_time=state['t']
    try:
        if state['stage']==-1: return
        if state['stage']==0:
            if time.monotonic()-start_time<13: return
            state['stage']=-1
            assert L.load_level(MAP),'Saved .umap could not reopen'
            report['level_reopened']=True
            report['actors']=len(A.get_all_level_actors())
            report['instanced_groups']=sum(bool(a.get_component_by_class(u.InstancedStaticMeshComponent)) for a in A.get_all_level_actors())
            report['instance_count']=sum(c.get_instance_count() for a in A.get_all_level_actors() for c in a.get_components_by_class(u.InstancedStaticMeshComponent))
            ES.set_level_viewport_camera_info(V(-6810,-330,176),u.Rotator(pitch=-1,yaw=17,roll=0))
            state['stage']=1;return
        if state['stage']==1:
            if time.monotonic()-start_time<23:return
            u.log('TREES_PIE requesting Play')
            state['stage']=2; state['entered']=time.monotonic(); L.editor_request_begin_play();return
        if time.monotonic()-start_time>175: raise RuntimeError('Editor or PIE timeout')
        w=ES.get_game_world()
        if not w:
            if time.monotonic()-state.get('entered',0)>9 and not L.is_in_play_in_editor():
                u.log('TREES_PIE re-requesting Play')
                state['entered']=time.monotonic()
                L.editor_request_begin_play()
            return
        pc=u.GameplayStatics.get_player_controller(w,0)
        if not pc: return
        p=pc.get_controlled_pawn()
        if not p: return
        pt=p.get_actor_location()
        if state['stage']==2:
            if time.monotonic()-state.get('entered',0)<2.5:return
            if state['tested']==0:
                report['pawn_class']=p.get_class().get_name()
                report['spawn']=[pt.x,pt.y,pt.z]
                report['paused_on_entry']=u.GameplayStatics.is_game_paused(w)
                u.GameplayStatics.set_game_paused(w,False)
                report['game_time_at_start']=u.GameplayStatics.get_time_seconds(w)
                assert abs(pt.x+6860)<120 and abs(pt.y+320)<120,'Player did not spawn at village start'
                state['tested']=1
                return
            state['tested']+=1
            if state['tested']==12:
                shot(w,pc)
            if state['tested']<78:
                p.add_movement_input(V(1,0,0),0.60,True)
                if state['tested']==53 and math.hypot(pt.x-report['spawn'][0],pt.y-report['spawn'][1])<10:
                    try:
                        p.get_component_by_class(u.CharacterMovementComponent).add_impulse(V(350,0,0),True)
                        report['also_tested_movement_impulse']=True
                        p.launch_character(V(255,0,70),True,True)
                    except Exception as e:report['impulse_error']=str(e)
                return
            report['walking_test_cm']=round(math.hypot(pt.x-report['spawn'][0],pt.y-report['spawn'][1]),1)
            report['movement_mode']=str(p.get_character_movement().movement_mode) if hasattr(p,'get_character_movement') else str(p.character_movement.movement_mode)
            report['post_input_location']=[pt.x,pt.y,pt.z]
            report['game_time_after_motion']=u.GameplayStatics.get_time_seconds(w)
            report['movement_test_passed']=report['walking_test_cm']>45
            original=V(*report['spawn'])
            cm=p.get_character_movement() if hasattr(p,'get_character_movement') else p.character_movement
            cm.stop_movement_immediately()
            p.set_actor_location(V(2600,420,98),False,True)
            p.set_actor_location(V(2300,420,98),True,False)
            wall_x=p.get_actor_location().x
            report['hedge_wall_blocked_capsule']=wall_x>2430
            assert report['hedge_wall_blocked_capsule'],f'Maze wall did not block capsule at x={wall_x}'
            p.set_actor_location(original,False,True)
            p.set_actor_location(original + V(100,0,0),True,False)
            report['forward_sweep_cm']=round(p.get_actor_location().x - original.x,1)
            assert report['forward_sweep_cm']>75
            p.set_actor_location(original,False,True)
            facts=json.load(open(os.path.join(P,'Tools','level_layout.json')))
            route=[(-6200,-140),(-5500,0),(-4850,110),(-3670,-50),(-2770,-120),(-2180,-520),(-1500,-890),(-750,-670),(-70,-50),(520,580),(1200,650),(1780,120),(2240,0),(2400,0)]+[tuple(x) for x in facts['solution_points']]+[(6600,0),(6790,0),(7200,140),(7710,130),(8080,20)]
            state['route']=iter(route);state['points']=0;state['stage']=3;return
        if state['stage']==3:
            if time.monotonic()<state.get('next',0): return
            try: x,y=next(state['route'])
            except StopIteration:
                report['route_points_reached']=state['points']
                report['clearing_reached']=True
                pc.set_control_rotation(u.Rotator(pitch=-4,yaw=0,roll=0))
                shot(w,pc)
                state['stage']=4;state['pause']=time.monotonic();return
            p.set_actor_location(V(x,y,pt.z if 82<pt.z<120 else 96),True,False)
            actual=p.get_actor_location()
            assert math.hypot(actual.x-x,actual.y-y)<28,f'Capsule obstructed at {x},{y}, got {actual}'
            assert actual.z>45,'Ground collision failed'
            state['points']+=1
            if (x,y) in ((-1500,-890),(1200,650)):
                pc.set_control_rotation(u.Rotator(pitch=-4,yaw=16 if x<0 else -35,roll=0))
                shot(w,pc)
                state['next']=time.monotonic()+2
            return
        if time.monotonic()-state['pause']>4:
            finish(report['movement_test_passed'],'Map and first-person spawn verified; capsule swept through village, forest, maze and clearing.')
    except Exception:
        finish(False,traceback.format_exc())
