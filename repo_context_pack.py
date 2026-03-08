#!/usr/bin/env python3
"""Repo Context Pack

快速把多个仓库的关键信息打包成一份可喂给 AI 的上下文摘要。
"""

from __future__ import annotations

import argparse
import json
import os
from collections import Counter
from pathlib import Path
from typing import Iterable

TEXT_EXTENSIONS = {
    ".py",
    ".ts",
    ".tsx",
    ".js",
    ".jsx",
    ".go",
    ".rs",
    ".java",
    ".kt",
    ".md",
    ".yml",
    ".yaml",
    ".json",
    ".toml",
    ".sh",
}

IGNORE_DIRS = {".git", "node_modules", "dist", "build", ".next", "venv", ".venv", "__pycache__"}


def is_repo(path: Path) -> bool:
    return (path / ".git").exists()


def iter_source_files(repo: Path, max_files: int = 800) -> Iterable[Path]:
    count = 0
    for root, dirs, files in os.walk(repo):
        dirs[:] = [d for d in dirs if d not in IGNORE_DIRS]
        for name in files:
            p = Path(root) / name
            if p.suffix.lower() in TEXT_EXTENSIONS:
                yield p
                count += 1
                if count >= max_files:
                    return


def count_lines(file_path: Path) -> int:
    try:
        with file_path.open("r", encoding="utf-8", errors="ignore") as f:
            return sum(1 for _ in f)
    except OSError:
        return 0


def summarize_repo(repo: Path, max_files: int = 800) -> dict:
    files = list(iter_source_files(repo, max_files=max_files))
    ext_counter = Counter(p.suffix.lower() for p in files)
    total_lines = sum(count_lines(f) for f in files)

    top_files = sorted(files, key=lambda p: p.stat().st_size if p.exists() else 0, reverse=True)[:8]

    return {
        "repo": repo.name,
        "path": str(repo.resolve()),
        "file_count": len(files),
        "line_count": total_lines,
        "top_extensions": ext_counter.most_common(8),
        "largest_files": [str(f.relative_to(repo)) for f in top_files],
    }


def build_pack(repo_paths: list[Path], max_files: int = 800) -> dict:
    summaries = [summarize_repo(r, max_files=max_files) for r in repo_paths]
    combined_ext = Counter()
    for s in summaries:
        for ext, n in s["top_extensions"]:
            combined_ext[ext] += n

    return {
        "repo_count": len(summaries),
        "repos": summaries,
        "combined_top_extensions": combined_ext.most_common(10),
    }


def format_markdown(pack: dict) -> str:
    lines = [
        "# Repo Context Pack",
        "",
        f"- 仓库数量: **{pack['repo_count']}**",
        f"- 主要语言/文件后缀: `{pack['combined_top_extensions']}`",
        "",
    ]
    for repo in pack["repos"]:
        lines.extend(
            [
                f"## {repo['repo']}",
                f"- 路径: `{repo['path']}`",
                f"- 文件数: {repo['file_count']}",
                f"- 总行数(估算): {repo['line_count']}",
                f"- 主要后缀: `{repo['top_extensions']}`",
                "- 大文件(前8):",
            ]
        )
        lines.extend([f"  - `{f}`" for f in repo["largest_files"]])
        lines.append("")
    return "\n".join(lines)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build a context pack for multiple repos")
    parser.add_argument("repos", nargs="+", help="仓库路径列表")
    parser.add_argument("--max-files", type=int, default=800, help="每个仓库最多扫描文件数")
    parser.add_argument("--out-json", default="context-pack.json", help="JSON 输出路径")
    parser.add_argument("--out-md", default="context-pack.md", help="Markdown 输出路径")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    repo_paths = [Path(p).expanduser().resolve() for p in args.repos]

    invalid = [str(p) for p in repo_paths if not p.exists() or not is_repo(p)]
    if invalid:
        print("以下路径不是 git 仓库或不存在:")
        for p in invalid:
            print(f"- {p}")
        return 2

    pack = build_pack(repo_paths, max_files=args.max_files)

    Path(args.out_json).write_text(json.dumps(pack, ensure_ascii=False, indent=2), encoding="utf-8")
    Path(args.out_md).write_text(format_markdown(pack), encoding="utf-8")

    print(f"Done. repos={pack['repo_count']} json={args.out_json} md={args.out_md}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
