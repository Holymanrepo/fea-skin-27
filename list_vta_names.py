import UnityPy

bundle_path = r"C:\XboxGames\Football Manager 27\Content\fm_Data\StreamingAssets\aa\StandaloneWindows64\ui-visualtreeassets_assets_matchvisualtreeassetpreload.bundle"
env = UnityPy.load(bundle_path)

names = {}
for obj in env.objects:
    try:
        data = obj.read()
        nm = getattr(data, 'm_Name', None)
        if nm:
            names.setdefault(nm, []).append(obj.path_id)
    except Exception:
        pass

for nm in sorted(names):
    print(f"{nm}: {names[nm]}")