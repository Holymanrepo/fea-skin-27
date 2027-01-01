import UnityPy

bundle_path = r"C:\XboxGames\Football Manager 27\Content\fm_Data\StreamingAssets\aa\StandaloneWindows64\ui-visualtreeassets_assets_matchvisualtreeassetpreload.bundle"
env = UnityPy.load(bundle_path)

classes = set()
for obj in env.objects:
    try:
        data = obj.read()
        ridmap = {r.rid: r for r in data.references.RefIds} if hasattr(data, 'references') else {}
    except Exception:
        continue
    # collect classes from this object's tree if it's a VTA
    # We'll just read m_Name? Instead, walk references recursively collecting m_Classes
    def walk(ref, seen):
        if ref is None or ref.rid in seen or ref.rid == -2:
            return
        seen.add(ref.rid)
        d = ref.data
        cls = getattr(d, 'm_Classes', None)
        if isinstance(cls, list):
            for c in cls:
                classes.add(str(c))
        children = getattr(d, 'm_Children', None)
        if isinstance(children, list):
            for c in children:
                crid = getattr(c, 'rid', None)
                if crid is not None:
                    walk(ridmap.get(crid), seen)
    if hasattr(data, 'references'):
        # find rid 1000
        r1000 = ridmap.get(1000)
        if r1000:
            walk(r1000, set())

for c in sorted(classes):
    print(c)