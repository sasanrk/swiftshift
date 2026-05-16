# components/utils.py
import pathspec
from pathlib import Path
from typing import Tuple, List

# لیست فایل‌ها و پوشه‌های exclude پیش‌فرض
EXCLUDED_DIRS = [
    ".git",
    ".next",
    "vendor",
    "node_modules",
    "app/build",
    "android/app/build",
    "build",
    "dist",
    "__pycache__",
    ".pytest_cache",
    ".coverage",
    "coverage",
    "htmlcov",
    ".tox",
    ".venv",
    "venv",
    "venv.bak",
    ".mypy_cache",
    ".dmypy.json",
    "dmypy.json",
    ".idea",
    ".vscode",
    "*.egg-info",
    ".DS_Store",
    "Thumbs.db",
    "target",
    "bin",
    "obj",
    "packages",
    ".nuget",
    "logs",
]

def load_gitignore_specs(project_path: Path) -> Tuple[pathspec.PathSpec, pathspec.PathSpec]:
    """بارگذاری و پردازش فایل .gitignore"""
    gitignore = project_path / ".gitignore"
    positive_patterns = []
    negative_patterns = []

    if gitignore.exists():
        with gitignore.open("r", encoding="utf-8") as f:
            for raw in f:
                line = raw.strip()
                if not line or line.startswith("#"):
                    continue
                if line.startswith("!"):
                    negative_patterns.append(line[1:].strip())
                else:
                    positive_patterns.append(line)

    pos_spec = pathspec.PathSpec.from_lines("gitwildmatch", positive_patterns)
    neg_spec = pathspec.PathSpec.from_lines("gitwildmatch", negative_patterns)
    return pos_spec, neg_spec

def path_rel_safe(path: Path) -> str:
    """تبدیل مسیر به فرمت امن"""
    return str(path.as_posix())

def path_contains_excluded(rel_path: str, additional_excludes: List[str]) -> bool:
    """بررسی وجود مسیر در لیست exclude"""
    parts = rel_path.replace("\\", "/").split("/")
    for part in parts:
        if part in EXCLUDED_DIRS:
            return True
        if part in additional_excludes:
            return True
        for ex in additional_excludes:
            if rel_path == ex or rel_path.startswith(ex + "/"):
                return True
    return False

def is_ignored(rel_path: str, pos_spec, neg_spec) -> bool:
    """بررسی ignore بودن فایل بر اساس gitignore"""
    pos_match = bool(pos_spec.match_file(rel_path))
    neg_match = bool(neg_spec.match_file(rel_path))
    return pos_match and not neg_match

def format_file_size(size_bytes: int) -> str:
    """فرمت کردن اندازه فایل"""
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    elif size_bytes < 1024 * 1024 * 1024:
        return f"{size_bytes / (1024 * 1024):.1f} MB"
    else:
        return f"{size_bytes / (1024 * 1024 * 1024):.1f} GB"
