r"""
rebuild_index.py - Scan Cubox articles and build metadata index

Usage:
  python rebuild_index.py --vault "C:\Users\xxx\Documents\Obsidian Vault"

Auto-detects the latest Cubox_Raw_* directory, scans all .md files,
extracts YAML frontmatter + has_annotations flag, outputs to 文章索引.json.
"""

import os, json, yaml, re, argparse
from datetime import date, datetime

FIELDS = ["id", "title", "article_title", "tags", "create_time", "update_time",
          "domain", "url", "cubox_url", "words_count", "type"]


def find_latest_raw_dir(vault_root):
    cubox_dir = os.path.join(vault_root, "Cubox")
    if not os.path.isdir(cubox_dir):
        raise FileNotFoundError(f"No Cubox directory found under {vault_root}")
    raw_dirs = [d for d in os.listdir(cubox_dir) if d.startswith("Cubox_Raw_")]
    if not raw_dirs:
        raise FileNotFoundError(f"No Cubox_Raw_* directory found under {cubox_dir}")
    raw_dirs.sort()
    return os.path.join(cubox_dir, raw_dirs[-1])


def main():
    parser = argparse.ArgumentParser(description="Rebuild Cubox article index")
    parser.add_argument("--vault", required=True, help="Path to Obsidian Vault root")
    parser.add_argument("--output", default=None, help="Output JSON path (default: <vault>/文章索引.json)")
    args = parser.parse_args()

    vault_root = args.vault
    output_path = args.output or os.path.join(vault_root, "文章索引.json")
    vault_dir = find_latest_raw_dir(vault_root)

    index = []
    errors = []

    for fname in sorted(os.listdir(vault_dir)):
        if not fname.endswith(".md"):
            continue
        fpath = os.path.join(vault_dir, fname)
        with open(fpath, "r", encoding="utf-8") as f:
            content = f.read()

        if not content.startswith("---"):
            errors.append(f"{fname}: no frontmatter")
            continue
        end = content.find("---", 3)
        if end == -1:
            errors.append(f"{fname}: no closing ---")
            continue
        yaml_str = content[3:end].strip()

        try:
            fm = yaml.safe_load(yaml_str)
        except Exception as e:
            errors.append(f"{fname}: yaml error: {e}")
            continue

        if not isinstance(fm, dict):
            errors.append(f"{fname}: not a dict")
            continue

        entry = {}
        for key in FIELDS:
            val = fm.get(key)
            if key == "tags":
                if isinstance(val, list):
                    entry[key] = ", ".join(str(v) for v in val) if val else None
                elif val is None:
                    entry[key] = None
                else:
                    entry[key] = str(val)
            else:
                if isinstance(val, (date, datetime)):
                    entry[key] = val.isoformat()
                else:
                    entry[key] = val

        has_annotations = bool(re.search(r"^## Annotations", content, re.MULTILINE))
        entry["has_annotations"] = has_annotations

        entry["file_path"] = fpath.replace(vault_root + os.sep, "")
        entry["file_name"] = fname
        index.append(entry)

    index.sort(key=lambda x: x.get("file_name", ""))

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(index, f, ensure_ascii=False, indent=4)

    annotated = sum(1 for e in index if e["has_annotations"])
    result = {
        "status": "ok",
        "scanned_dir": vault_dir,
        "total": len(index),
        "annotated": annotated,
        "errors": errors,
        "output": output_path
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
