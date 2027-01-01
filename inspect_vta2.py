import UnityPy

bundle_path = r"C:\XboxGames\Football Manager 27\Content\fm_Data\StreamingAssets\aa\StandaloneWindows64\ui-visualtreeassets_assets_matchvisualtreeassetpreload.bundle"
env = UnityPy.load(bundle_path)

target = -6243489578598291996
for obj in env.objects:
    if obj.path_id == target:
        data = obj.read()
        print("ALL FIELDS:")
        for k, v in data.__dict__.items():
            print(f"  {k}: {type(v).__name__} = {repr(v)[:300]}")
        # try export
        print("\n--- try export ---")
        try:
            raw = obj.get_raw_data() if hasattr(obj,'get_raw_data') else None
            print("raw len:", len(raw) if raw else None)
        except Exception as e:
            print("raw err:", e)
        break