import UnityPy

bundle_path = r"C:\XboxGames\Football Manager 27\Content\fm_Data\StreamingAssets\aa\StandaloneWindows64\ui-visualtreeassets_assets_matchvisualtreeassetpreload.bundle"
env = UnityPy.load(bundle_path)

# pick a PreMatchLineup VTA
target = 5764087807515346480  # PreMatchLineup
for obj in env.objects:
    if obj.path_id == target:
        data = obj.read()
        ridmap = {}
        for ref in data.references.RefIds:
            ridmap[ref.rid] = ref
        lines = []
        def show(rid, depth=0):
            ref = ridmap.get(rid)
            if ref is None:
                lines.append("  "*depth + f"<rid {rid} not found>")
                return
            d = ref.data
            name = getattr(d, 'm_Name', None)
            fulltype = getattr(d, 'm_FullTypeName', None)
            vid = getattr(d, 'm_Id', None)
            classes = getattr(d, 'm_Classes', None)
            cls_str = " ".join(str(c) for c in classes) if isinstance(classes, list) else ""
            typestr = fulltype if fulltype else getattr(ref.type, 'class', '?')
            lines.append("  "*depth + f"[{typestr}] name='{name}' id={vid} classes='{cls_str}' rid={rid}")
            children = getattr(d, 'm_Children', None)
            if isinstance(children, list):
                for c in children:
                    crid = getattr(c, 'rid', None)
                    if crid is not None and crid != -2:
                        show(crid, depth+1)
        show(1000, 0)
        out = "\n".join(lines)
        with open("prematch_vta.txt", "w", encoding="utf-8") as f:
            f.write(out)
        print("written", len(lines), "lines")
        break
else:
    print("target not found")