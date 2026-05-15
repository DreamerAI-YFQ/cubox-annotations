# cubox-annotations

Hermes Agent skill for extracting Cubox article annotations, highlights, and notes from an Obsidian Vault.

## Files

- `SKILL.md` — Hermes skill instructions and workflow.
- `scripts/rebuild_index.py` — scans Cubox article Markdown files and builds `文章索引.json`.
- `scripts/extract_annotations.py` — filters annotated articles and exports frontmatter + `## Annotations` to `Cubox/Cubox_Mark/`.

## Usage

Install or copy this repository as a Hermes skill, then load `cubox-annotations` when you need to extract Cubox annotations.

Typical commands:

```bash
python3 scripts/rebuild_index.py --vault "/path/to/Obsidian Vault"
python3 scripts/extract_annotations.py --vault "/path/to/Obsidian Vault" --days 7
python3 scripts/extract_annotations.py --vault "/path/to/Obsidian Vault" --tags "AI"
python3 scripts/extract_annotations.py --vault "/path/to/Obsidian Vault" --all
```

Requires Python 3 and `pyyaml`.
