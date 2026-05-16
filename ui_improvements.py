# ui_improvements.py - بهبودهای UI برای smart_project_transfer_qt.py

# لیست فایل‌های exclude بهبود یافته
IMPROVED_EXCLUDED_DIRS = [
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
    ".env",
    ".venv",
    "venv",
    "env",
    "ENV",
    "env.bak",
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
    "tmp",
    "temp",
]

# استایل مدرن ویندوزی
MODERN_WINDOWS_STYLE = """
QWidget {
    font-family: 'Segoe UI', Arial, sans-serif;
    font-size: 11px;
    background-color: #f5f5f5;
}

QMainWindow {
    background-color: #ffffff;
}

QLineEdit {
    padding: 10px 12px;
    border: 2px solid #e1e5e9;
    border-radius: 8px;
    background-color: #ffffff;
    font-size: 12px;
    selection-background-color: #0078d4;
}

QLineEdit:focus {
    border-color: #0078d4;
    outline: none;
}

QPushButton {
    padding: 10px 20px;
    border: none;
    border-radius: 6px;
    background-color: #0078d4;
    color: white;
    font-weight: 600;
    font-size: 12px;
    min-width: 80px;
}

QPushButton:hover {
    background-color: #106ebe;
}

QPushButton:pressed {
    background-color: #005a9e;
}

QPushButton:disabled {
    background-color: #cccccc;
    color: #666666;
}

QPushButton#startBtn {
    background-color: #107c10;
}

QPushButton#startBtn:hover {
    background-color: #0e6e0e;
}

QPushButton#stopBtn {
    background-color: #d13438;
}

QPushButton#stopBtn:hover {
    background-color: #b52d32;
}

QProgressBar {
    height: 20px;
    border: 1px solid #e1e5e9;
    border-radius: 10px;
    background-color: #f3f2f1;
    text-align: center;
    font-weight: 600;
}

QProgressBar::chunk {
    background-color: #0078d4;
    border-radius: 9px;
}

QTextBrowser {
    background-color: #ffffff;
    border: 1px solid #e1e5e9;
    border-radius: 8px;
    padding: 8px;
    font-family: 'Consolas', 'Courier New', monospace;
    font-size: 10px;
}

QTreeView {
    background-color: #ffffff;
    border: 1px solid #e1e5e9;
    border-radius: 8px;
    selection-background-color: #e3f2fd;
    alternate-background-color: #f8f9fa;
}

QTreeView::item {
    padding: 4px;
    border-bottom: 1px solid #f0f0f0;
}

QTreeView::item:selected {
    background-color: #0078d4;
    color: white;
}

QListWidget {
    background-color: #ffffff;
    border: 1px solid #e1e5e9;
    border-radius: 8px;
    padding: 4px;
}

QListWidget::item {
    padding: 6px;
    border-bottom: 1px solid #f0f0f0;
}

QListWidget::item:selected {
    background-color: #e3f2fd;
    color: #0078d4;
}

QGroupBox {
    font-weight: 600;
    border: 2px solid #e1e5e9;
    border-radius: 8px;
    margin-top: 10px;
    padding-top: 10px;
}

QGroupBox::title {
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 8px 0 8px;
    background-color: #f5f5f5;
}

QLabel {
    color: #323130;
    font-weight: 500;
}

QFrame {
    background-color: #ffffff;
    border-radius: 8px;
}
"""
