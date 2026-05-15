---
name: cubox-annotations
description: Extract annotations (highlights + notes) from Cubox articles in Obsidian Vault. Use when user wants to export, extract, or view their article annotations/notes/highlights from Cubox. Trigger phrases include "提取笔记", "导出标注", "做过笔记的文章", "抽取笔记", "我的标注", "annotations".
version: 1.3.0
agent_created: true
---

# Cubox Annotations Extractor

从 Obsidian Vault 的 Cubox 文章中提取标注/笔记，输出到 Cubox_Mark 目录。

## 什么时候使用

用户想要提取、导出、查看 Cubox 文章中的标注/笔记/高亮时触发。典型请求：
- "帮我把最近7天做过笔记的文章抽取出来"
- "导出我标注过的文章"
- "提取标签为XX的笔记"
- "我的文章笔记有哪些"

## 前置条件

- **Python 3** + **pyyaml**：`pip install pyyaml`
  - WorkBuddy 环境下优先使用内置 Python（通常在 `~/.workbuddy/binaries/python/versions/` 下）
  - 若内置 Python 不可用，尝试系统 `python3` / `python`
  - 首次运行前先检查 pyyaml 是否已安装，未装则 `pip install pyyaml`
- 需要 Obsidian Vault 中有 Cubox 同步的文章（Cubox_Raw_* 目录）

## 配置

**必须先确定用户的 Obsidian Vault 路径**，后续所有命令都需要 `--vault` 参数。

如果用户没说，按平台默认：
- Windows: `C:\Users\<用户名>\Documents\Obsidian Vault`
- macOS: `~/Documents/Obsidian Vault`
- Linux: `~/Obsidian Vault`

## 运行方式（跨平台）

**关键：不同平台运行 Python 脚本的方式不同，AI 必须根据当前平台选择正确方式。**

### Windows (PowerShell)

Windows 下直接 `& python` 调用 stdout 会被吞，必须用 `Start-Process` + 重定向：

```powershell
$outFile = "$env:TEMP\cubox_output.txt"
$errFile = "$env:TEMP\cubox_error.txt"
Start-Process -FilePath "<python_exe>" -ArgumentList '"<skill_dir>/scripts/rebuild_index.py" --vault "<vault_path>"' -RedirectStandardOutput $outFile -RedirectStandardError $errFile -NoNewWindow -Wait
Get-Content $outFile -Encoding UTF8
```

- `<python_exe>`: WorkBuddy 内置 Python 绝对路径（如 `C:\Users\xxx\.workbuddy\binaries\python\versions\3.x.x\python.exe`），或系统 `python.exe`
- `-ArgumentList`: 含空格路径时必须用**单字符串格式** `'"script.py" --vault "C:\path with space"'`，不要用数组格式

### macOS / Linux (Bash)

直接运行即可，无需 Start-Process 包裹：

```bash
python3 <skill_dir>/scripts/rebuild_index.py --vault "<vault_path>"
```

## 意图识别与参数映射

**关键原则：根据用户意图自动选择筛选参数，不要无脑跑 `--all`。**

| 用户意图 | 识别信号 | 脚本参数 |
|----------|----------|----------|
| 按时间范围 | "最近N天"、"本周"、"最近一个月" | `--days N`（7天=7，一个月=30） |
| 按标签 | "标签为XX"、"XX分类的" | `--tags XX` |
| 按标题 | "XX那篇文章"、"标题含XX的" | `--title XX` |
| 全量提取 | "所有"、"全部"、"都" | `--all` |
| 模糊意图 | "帮我提取笔记"、"我做过笔记的" | 先读索引展示列表，问用户要哪些 |

**组合条件**：用户说"最近7天标签为测试的" → `--days 7 --tags 测试`

**`--all` 只在用户明确要求全量时才使用。**

## 工作流程

### Step 1: 重建索引（可选）

如果索引可能过期（新文章同步后），先运行索引脚本：

```bash
python <skill_dir>/scripts/rebuild_index.py --vault "<vault_path>"
```

- `<skill_dir>` = 本 skill 所在目录
- `<vault_path>` = 用户的 Obsidian Vault 根目录路径
- 运行方式见上方「运行方式（跨平台）」章节

### Step 2: 识别意图 → 读索引筛选

根据用户请求识别意图（见上方映射表），然后直接读取索引文件按条件筛选：

```
<vault_path>/文章索引.json
```

关键筛选字段：
- `has_annotations: true` — 只有 true 的才可能有笔记
- `create_time` — 按日期筛选
- `tags` — 按标签筛选
- `title` — 按标题筛选

**重要：先读索引（几KB），不要直接读 .md 文件，节省 token。**

**如果用户意图模糊**（比如只说"帮我提取笔记"），展示命中列表让用户选择，不要直接跑脚本。

### Step 3: 按意图运行提取脚本

根据意图映射结果运行提取脚本：

```bash
python <skill_dir>/scripts/extract_annotations.py --vault "<vault_path>" --days 7
python <skill_dir>/scripts/extract_annotations.py --vault "<vault_path>" --tags 测试
python <skill_dir>/scripts/extract_annotations.py --vault "<vault_path>" --title Zed
python <skill_dir>/scripts/extract_annotations.py --vault "<vault_path>" --all
```

参数可组合：`--days 7 --tags 测试`

运行方式见上方「运行方式（跨平台）」章节。

### Step 4: 向用户报告

告知用户：
- 索引中共多少篇文章，有多少篇有笔记
- 筛选条件命中了多少篇
- 实际提取了多少篇
- 输出到哪个目录（`<vault_path>/Cubox/Cubox_Mark/`）
- 跳过了多少篇（无笔记）

## 目录结构约定

```
<Obsidian Vault>/
├── Cubox/
│   ├── Cubox_Raw_*/        ← Cubox 同步的原文（脚本自动检测最新的）
│   └── Cubox_Mark/         ← 提取的笔记输出目录
├── 文章索引.json            ← 索引文件（脚本生成）
└── ...
```

## 提取逻辑

每篇 Cubox 导出的 .md 结构：
```
---           ← frontmatter（元数据）
id: ...
title: ...
tags: ...
---
## Description    ← 摘要
## Original_Links ← 链接
## Content        ← 正文
## Annotations    ← 笔记/高亮（不一定有）
> 高亮文本...
用户评论
```

提取规则：
1. 只有包含 `## Annotations` 的文章才会处理
2. 输出 = frontmatter 原文 + Annotations 部分（含高亮和评论）
3. 不含 Content / Description / Original_Links

## 注意事项

- **跨平台运行**：见上方「运行方式（跨平台）」章节，Windows 必须用 Start-Process，macOS/Linux 直接跑
- **Python 路径**：WorkBuddy 内置 Python 路径因用户/版本不同而变化，运行前先检测可用 Python（见前置条件）
- 索引脚本会自动检测最新的 `Cubox_Raw_*` 目录
- 只提取有 Annotations 的文章，没有笔记的自动跳过
- 输出的 .md 文件只包含 frontmatter + Annotations，不含正文
- **迁移到新电脑**：拷贝整个 skill 目录即可，运行时只需确认：(1) Python + pyyaml 可用 (2) `--vault` 指向正确的 Obsidian Vault 路径
