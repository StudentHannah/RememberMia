# Remember Mia – Find Her Before Dark

Unreal Engine **5.8.4** · Blueprint project · editable environment.

## Open and play
1. Open `RememberMia.uproject` in Unreal Engine 5.8.4. For the latest version, open **Content → RememberMia → Maps → L_RememberMia_Wald** in the Content Browser. The default startup and game map remain `L_RememberMia_Natur`, and the original `L_RememberMia` is preserved alongside it.
2. Click **Play**, then click the viewport to capture mouse input. Move with **WASD** and look with the mouse. **Esc** returns to the editor.
3. Follow the cottage lane into the woodland. The main trail leads to the stone posts at the hedge maze entrance. The exit leads to the bench and flowers.

## Woodland revision
The latest level adds species-specific trees while retaining the paths and maze. See the [woodland notes](Tools/TreeStudy/README.md) for asset credits and collision verification. The imported Unreal assets are included; local generation downloads and tooling caches are not needed to open the project.

## Naturalism revision
Textured terrain, rebuilt cottage roofs and details, new woodland and hedge foliage, and adjusted evening light. The Mac playtest verified first-person movement and the main route to the clearing. See [Naturalism notes](Tools/Naturalism/README.md) for asset credits and limitations.

## Editing and handoff
- Environment actor groups appear in the World Outliner: Terrain, Village, Forest, Hedge Maze, Clearing, Sky and Lighting, Gameplay.
- Most repeated objects are Hierarchical Instanced Static Mesh groups, with distance culling for small vegetation. House materials and authored static meshes are in `Content/RememberMia`.
- Open `04 Hedge Maze/Puzzle markers` for blank, labelled signposts. The generated grid contains 90 cells, 10 dead ends, seven placed signposts and several alternative loops. The technical route is recorded in `Tools/level_layout.json`.
- `Tools/build_mia.py` is the original deterministic builder. It refuses to overwrite a saved level. Subsequent visual passes are recorded under `Tools`; you do not need to rerun them to use the map.
- See `Tools/ASSET_SOURCES.md` for the template, original meshes and CC0 materials.

## Scope
Exterior environment only. Houses have no walkable interiors. Vegetation is procedurally modeled and the look is a stylized naturalism, not photogrammetry. The core terrain is deliberately gentle to preserve accessible trails. Menu, quiz, phone, timer, Mia and sound design are outside this delivery. No packaged build or Windows compatibility test is included.

## Local verification
On the Mac Studio, the final saved level was reopened in Unreal Engine 5.8.4. In Play In Editor, the intended First Person Blueprint spawned at the village, walked under normal CharacterMovement, was blocked by the hedge perimeter, and passed a swept-capsule test through 49 consecutive route points to the clearing. See `Tools/playtest.json`; `Previews/` contains two images from the real editor run. The test did not cover every branch or benchmark frame rate.
