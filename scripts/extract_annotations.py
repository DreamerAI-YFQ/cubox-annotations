r"""
extract_annotations.py - Extract Annotations from Cubox articles

Usage:
  python extract_annotations.py --vault "C:\Users\xxx\Documents\Obsidian Vault" --days 7
  python extract_annotations.py --vault "C:\Users\xxx\Documents\Obsidian Vault" --tags 测试
  python extract_annotations.py --vault "C:\Users\xxx\Documents\Obsidian Vault" --title Zed
  python extract_annotations.py --vault "C:\Users\xxx\Documents\Obsidian Vault" --all

Filters articles from the index that have annotations,
then extracts frontmatter + Annotations section to Cubox_Mark/.
"""

import os, json, re, argparse
from datetime import datetime, timedelta


def load_index(vault_root):
    index_path = os.path.join(vault_root, "文章索引.json")
    with open(index_path, "r", encoding="utf-8") as f:
        return json.load(f)


def filter_by_days(entries, days):
    cutoff = datetime.now().date() - timedelta(days=days)
    result = []
    for e in entries:
        ct = e.get("create_time", "")
        if ct:
            try:
                d = datetime.strptime(ct, "%Y-%m-%d").date()
                if d >= cutoff:
                    result.append(e)
            except ValueError:
                pass
    return result


def filter_by_tags(entries, tags_input):
    tags_set = set(t.strip() for t in tags_input.split(","))
    result = []
    for e in entries:
        article_tags = set()
        raw = e.get("tags") or ""
        if raw:
            article_tags = set(t.strip() for t in raw.split(","))
        if tags_set & article_tags:
            result.append(e)
    return result


def filter_by_title(entries, keyword):
    kw = keyword.lower()
    return [e for e in entries if kw in (e.get("title") or "").lower()]


def extract_annotations(content):
    """Extract the Annotations section from a full .md file."""
    match = re.search(r"(^## Annotations\s*.*)", content, re.MULTILINE)
    if not match:
        return None
    start = match.start()
    return content[start:].rstrip() + "\n"


def extract_frontmatter_raw(content):
    """Extract raw frontmatter text (including --- delimiters)."""
    if not content.startswith("---"):
        return None
    end = content.find("---", 3)
    if end == -1:
        return None
    return content[:end + 3]


def process_article(vault_root, entry):
    """Read source file, extract frontmatter + annotations, write to Cubox_Mark."""
    fpath = os.path.join(vault_root, entry["file_path"])

    with open(fpath, "r", encoding="utf-8") as f:
        content = f.read()

    fm = extract_frontmatter_raw(content)
    if fm is None:
        return None, "no frontmatter"

    ann = extract_annotations(content)
    if ann is None:
        return None, "no annotations"

    output = fm + "\n" + ann

    output_dir = os.path.join(vault_root, "Cubox", "Cubox_Mark")
    os.makedirs(output_dir, exist_ok=True)
    out_path = os.path.join(output_dir, entry["file_name"])
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(output)

    return out_path, None


def main():
    parser = argparse.ArgumentParser(description="Extract annotated articles from Cubox")
    parser.add_argument("--vault", required=True, help="Path to Obsidian Vault root")
    parser.add_argument("--days", type=int, help="Filter by days (e.g. 7 for last 7 days)")
    parser.add_argument("--tags", type=str, help="Filter by tags (comma-separated)")
    parser.add_argument("--title", type=str, help="Filter by title keyword")
    parser.add_argument("--all", action="store_true", help="Process all annotated articles")
    args = parser.parse_args()

    vault_root = args.vault
    index = load_index(vault_root)

    # Only keep articles with annotations
    candidates = [e for e in index if e.get("has_annotations")]

    # Apply filters
    filtered = candidates
    if args.days:
        filtered = filter_by_days(filtered, args.days)
    if args.tags:
        filtered = filter_by_tags(filtered, args.tags)
    if args.title:
        filtered = filter_by_title(filtered, args.title)

    if not filtered:
        result = {
            "status": "no_match",
            "message": "No annotated articles found matching the criteria",
            "extracted": []
        }
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return

    # Process each article
    extracted = []
    skipped = []
    for entry in filtered:
        out_path, error = process_article(vault_root, entry)
        if out_path:
            extracted.append({
                "file_name": entry["file_name"],
                "title": entry.get("title"),
                "tags": entry.get("tags"),
                "create_time": entry.get("create_time"),
                "output": out_path
            })
        else:
            skipped.append({
                "file_name": entry["file_name"],
                "reason": error
            })

    result = {
        "status": "ok",
        "total_indexed": len(index),
        "total_annotated": len(candidates),
        "filtered": len(filtered),
        "extracted": len(extracted),
        "skipped": len(skipped),
        "details": extracted
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
