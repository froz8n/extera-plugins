import ast
import hashlib
import json
from pathlib import Path

catalog = dict(schema=1, name="Frost Plugins", author="froz8n", plugins=[])
seen = set()
for path in sorted(Path("plugins").rglob("*.plugin")):
    data = path.read_bytes()
    meta = {}
    for node in ast.parse(data).body:
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name):
            key = node.targets[0].id
            if key in ("__id__", "__name__", "__version__", "__description__", "__author__", "__icon__", "__category__", "__sdk_version__", "__app_version__"):
                meta[key.strip("_")] = ast.literal_eval(node.value)
    for k in ("id", "name", "version"):
        if not meta.get(k):
            raise ValueError(f"{path}: missing {k}")
    if meta["id"] in seen:
        raise ValueError("Duplicate plugin id")
    seen.add(meta["id"])
    if isinstance(meta.get("category"), str):
        meta["category"] = [meta["category"]]
    meta.update(file=path.as_posix(), size=len(data), sha256=hashlib.sha256(data).hexdigest())
    catalog["plugins"].append(meta)
Path("extera-plugins.json").write_text(json.dumps(catalog, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")
