import UnityPy

bundle_path = r"C:\XboxGames\Football Manager 27\Content\fm_Data\StreamingAssets\aa\StandaloneWindows64\ui-visualtreeassets_assets_matchvisualtreeassetpreload.bundle"
env = UnityPy.load(bundle_path)

target = -6243489578598291996
for obj in env.objects:
    if obj.path_id == target:
        data = obj.read()
        refs = data.references
        print("references version:", refs.version)
        print("num RefIds:", len(refs.RefIds))
        # find rid 1000
        for ref in refs.RefIds:
            if getattr(ref, 'rid', None) == 1000:
                print("FOUND rid 1000")
                print("type:", ref.type)
                # dump
                for k,v in ref.__dict__.items():
                    print(f"  {k}: {type(v).__name__} = {repr(v)[:500]}")
        break