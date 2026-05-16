# components/config_manager.py
import os
import json
from pathlib import Path
from typing import Set, List

class ConfigManager:
    """مدیریت پیکربندی و تنظیمات برنامه"""
    
    def __init__(self):
        self.config_dir = Path.home() / ".smart_project_transfer"
        self.config_path = self.config_dir / "config.json"
        
        # تنظیمات پیش‌فرض
        self.custom_excludes: Set[str] = set()
        self.default_src: str = str(Path("D:/Dev"))
        self.default_dst: str = str(Path("G:/Dev"))
        self.parallel_copy_enabled: bool = True
        self.max_parallel_workers: int = 8
        self.max_file_size_mb: int = 100
        
        self.load()

    def load(self) -> None:
        """بارگذاری تنظیمات از فایل"""
        if not self.config_path.parent.exists():
            self.config_path.parent.mkdir(parents=True, exist_ok=True)
            
        if self.config_path.exists():
            try:
                with self.config_path.open("r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.custom_excludes = set(data.get("custom_excludes", []))
                    self.default_src = data.get("default_src", self.default_src)
                    self.default_dst = data.get("default_dst", self.default_dst)
                    self.parallel_copy_enabled = data.get("parallel_copy_enabled", True)
                    self.max_parallel_workers = int(data.get("max_parallel_workers", 8))
                    self.max_file_size_mb = int(data.get("max_file_size_mb", 100))
            except Exception as e:
                print(f"خطا در بارگذاری تنظیمات: {e}")
                self._reset_to_defaults()
        else:
            self._reset_to_defaults()

    def save(self) -> None:
        """ذخیره تنظیمات در فایل"""
        data = {
            "custom_excludes": sorted(list(self.custom_excludes)),
            "default_src": self.default_src,
            "default_dst": self.default_dst,
            "parallel_copy_enabled": self.parallel_copy_enabled,
            "max_parallel_workers": self.max_parallel_workers,
            "max_file_size_mb": self.max_file_size_mb,
        }
        
        self.config_dir.mkdir(parents=True, exist_ok=True)
        with self.config_path.open("w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def _reset_to_defaults(self) -> None:
        """بازنشانی به تنظیمات پیش‌فرض"""
        self.custom_excludes = set()
        self.default_src = str(Path("D:/Dev"))
        self.default_dst = str(Path("G:/Dev"))
        self.parallel_copy_enabled = True
        self.max_parallel_workers = 8
        self.max_file_size_mb = 100

    def add_exclude(self, path_rel: str) -> None:
        """اضافه کردن مسیر به لیست exclude"""
        path_rel = path_rel.strip().rstrip("/")
        if path_rel:
            self.custom_excludes.add(path_rel)
            self.save()

    def remove_exclude(self, path_rel: str) -> None:
        """حذف مسیر از لیست exclude"""
        path_rel = path_rel.strip().rstrip("/")
        if path_rel in self.custom_excludes:
            self.custom_excludes.remove(path_rel)
            self.save()

    def get_excludes(self) -> List[str]:
        """دریافت لیست exclude ها"""
        return sorted(list(self.custom_excludes))

    def set_defaults(self, src: str, dst: str) -> None:
        """تنظیم مسیرهای پیش‌فرض"""
        self.default_src = str(src)
        self.default_dst = str(dst)
        self.save()

    def get_max_file_size_bytes(self) -> int:
        """دریافت حداکثر اندازه فایل به بایت"""
        return self.max_file_size_mb * 1024 * 1024
