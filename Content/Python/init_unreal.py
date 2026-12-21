# Normally inert; enabled only by the local verification launcher.
import os, sys
if os.getenv('REMEMBER_MIA_VERIFY') == '1':
    tools = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'Tools'))
    sys.path.insert(0,tools)
    import verify_mia
    verify_mia.start()

# Optional local playtest for the separate naturalism map.
if os.getenv('REMEMBER_MIA_NATURE_VERIFY') == '1':
    naturalism = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'Tools', 'Naturalism'))
    sys.path.insert(0,naturalism)
    import verify_nature
    verify_nature.start()

# Optional local playtest for the separate woodland map.
if os.getenv('REMEMBER_MIA_TREE_VERIFY') == '1':
    trees = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'Tools', 'TreeStudy'))
    sys.path.insert(0,trees)
    import verify_trees
    verify_trees.start()

if os.getenv('REMEMBER_MIA_TREE_PREVIEW') == '1':
    trees = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'Tools', 'TreeStudy'))
    sys.path.insert(0,trees)
    import capture_trees
    capture_trees.start()
