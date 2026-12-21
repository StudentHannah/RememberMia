# Remember Mia: Woodland revision

Level: **L_RememberMia_Wald**. The previously revised **L_RememberMia_Natur** and the original **L_RememberMia** are preserved as comparison maps. This pass replaces the tree visuals at the established tree locations with four species-specific, textured meshes, with variations in size and rotation. Original trunk collision, paths, hedge maze and player start were retained. Look under **09 Tree Canopy** in the Outliner.

## Asset provenance

The four trees are from [tevy](https://tevy.dev/models), all CC0 1.0: [European Beech](https://tevy.dev/models/european-beech), [Silver Birch](https://tevy.dev/models/silver-birch), [Norway Spruce](https://tevy.dev/models/norway-spruce), [Scots Pine](https://tevy.dev/models/scots-pine). Pinned version 1 files were decoded. The LOD2 leaf atlases were converted to cut-out geometry to avoid visible opaque cards, and each resulting tree was given four Unreal detail levels. Material textures are included in the Unreal assets. The remaining asset sources are unchanged and documented under Naturalism.

The source assets and editor scripts are not needed to open or play the finished map.

Collision verification: the original and revised maps have the same blocking static mesh components and transforms, including the original hidden trunk collision, and identical first-person start transforms. The revised map was loaded in a standalone Unreal game with the First Person Game Mode.
