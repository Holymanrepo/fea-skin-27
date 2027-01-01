import UnityPy

bundle_path = r"C:\XboxGames\Football Manager 27\Content\fm_Data\StreamingAssets\aa\StandaloneWindows64\ui-visualtreeassets_assets_matchvisualtreeassetpreload.bundle"
env = UnityPy.load(bundle_path)

target = -6243489578598291996
for obj in env.objects:
    if obj.path_id == target:
        data = obj.read()
        vt = data.m_VisualTree
        print("m_VisualTree type:", type(vt))
        print("repr:", repr(vt)[:2000])
        # try to dump all attributes recursively
        def dump(o, depth=0, maxd=3):
            if depth > maxd:
                return
            if hasattr(o, '__dict__'):
                for k,v in o.__dict__.items():
                    print("  "*depth, k, ":", type(v).__name__, repr(v)[:200])
                    dump(v, depth+1, maxd)
            elif isinstance(o, (list, tuple)):
                print("  "*depth, f"list len={len(o)}")
                for i,item in enumerate(o[:5]):
                    dump(item, depth+1, maxd)
            elif isinstance(o, dict):
                print("  "*depth, f"dict len={len(o)}")
            else:
                pass
        dump(vt, 0, 2)
        break