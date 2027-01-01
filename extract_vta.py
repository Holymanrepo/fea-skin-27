import UnityPy

bundle_path = r"C:\XboxGames\Football Manager 27\Content\fm_Data\StreamingAssets\aa\StandaloneWindows64\ui-visualtreeassets_assets_matchvisualtreeassetpreload.bundle"
env = UnityPy.load(bundle_path)

target = -6243489578598291996
for obj in env.objects:
    if obj.path_id == target:
        data = obj.read()
        # build rid map
        ridmap = {}
        for ref in data.references.RefIds:
            ridmap[ref.rid] = ref
        # recursive dump
        lines = []
        def show(rid, depth=0):
            ref = ridmap.get(rid)
            if ref is None:
                lines.append("  "*depth + f"<rid {rid} not found>")
                return
            d = ref.data
            # extract name/type/classes
            name = getattr(d, 'm_Name', None) if hasattr(d,'m_Name') else None
            # VisualElementAsset fields
            fulltype = getattr(d, 'm_FullTypeName', None)
            vid = getattr(d, 'm_Id', None)
            classes = getattr(d, 'm_Classes', None)
            cls_str = ""
            if isinstance(classes, list):
                cls_str = " ".join(str(c) for c in classes)
            namestr = name if name else ""
            typestr = fulltype if fulltype else getattr(ref.type, 'class', '?')
            lines.append("  "*depth + f"[{typestr}] name='{namestr}' id={vid} classes='{cls_str}' rid={rid}")
            children = getattr(d, 'm_Children', None)
            if isinstance(children, list):
                for c in children:
                    crid = getattr(c, 'rid', None)
                    if crid is not None and crid != -2:
                        show(crid, depth+1)
        show(1000, 0)
        out = "\n".join(lines)
        with open("scoreboard_vta.txt", "w", encoding="utf-8") as f:
            f.write(out)
        print("written", len(lines), "lines")
        break