import UnityPy
import json

bundle_path = r"C:\XboxGames\Football Manager 27\Content\fm_Data\StreamingAssets\aa\StandaloneWindows64\ui-visualtreeassets_assets_matchvisualtreeassetpreload.bundle"
env = UnityPy.load(bundle_path)
print("Objects:")
for obj in env.objects:
    print(f"  {obj.type.name}: {obj.path_id} {getattr(obj, 'name', '')}")
print("Total:", len(env.objects))