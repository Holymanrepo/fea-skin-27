import UnityPy

bundle_path = r"C:\XboxGames\Football Manager 27\Content\fm_Data\StreamingAssets\aa\StandaloneWindows64\ui-visualtreeassets_assets_matchvisualtreeassetpreload.bundle"
env = UnityPy.load(bundle_path)

target = -6243489578598291996
for obj in env.objects:
    if obj.path_id == target:
        print("FOUND VTA", obj.path_id, obj.type.name)
        data = obj.read()
        print("type:", type(data))
        # dump all attributes
        for k in dir(data):
            if not k.startswith('_'):
                v = getattr(data, k)
                if isinstance(v, (str, int, float, bool)):
                    print(f"  {k} = {repr(v)[:500]}")
        # try to_json
        try:
            print("JSON:", data.to_json()[:5000] if hasattr(data,'to_json') else 'n/a')
        except Exception as e:
            print("to_json err:", e)
        break
else:
    print("target not found")