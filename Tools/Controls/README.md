# Remember Mia: Mouse and preview controls
- Mouse look response is scaled to 0.42 through IA_MouseLook. IA_Look and WASD are not changed.
- Unreal's BugItGo debug console command enables Ghost mode before and after the teleport. Do not leave a playable preview running after this command. Launch the map without cheat commands for hand-off so the pawn spawns normally under CharacterMovement with collision enabled.
- The previous mouse action asset is backed up in this folder.

Mouse look rollback: the experimental 0.42 modifier was removed, restoring the original mouse action. The game was relaunched without Ghost mode. Do not edit the engine template resource for a per-project sensitivity change.
