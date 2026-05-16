# components/file_transfer.py
import os
from pathlib import Path
from typing import List, Optional, Callable
from concurrent.futures import ThreadPoolExecutor, as_completed

from .utils import (
    load_gitignore_specs, 
    path_rel_safe, 
    path_contains_excluded, 
    is_ignored,
    format_file_size
)
from .config_manager import ConfigManager

class FileTransfer:
    """کلاس مدیریت انتقال فایل‌ها"""
    
    def __init__(self, config: ConfigManager):
        self.config = config
        
    def collect_copy_list(self, src: Path, pos_spec, neg_spec, 
                         custom_excludes: List[str], log_fn=None) -> List[str]:
        """جمع‌آوری لیست فایل‌هایی که باید کپی شوند"""
        to_copy = []
        max_size = self.config.get_max_file_size_bytes()
        
        for root, dirs, files in os.walk(src):
            root_path = Path(root)
            
            # فیلتر کردن پوشه‌ها
            for d in list(dirs):
                dir_path = root_path / d
                rel_dir = path_rel_safe(dir_path.relative_to(src))
                if path_contains_excluded(rel_dir, custom_excludes) or is_ignored(rel_dir, pos_spec, neg_spec):
                    dirs.remove(d)

            # فیلتر کردن فایل‌ها
            for f in files:
                file_path = root_path / f
                rel_file = path_rel_safe(file_path.relative_to(src))
                
                if path_contains_excluded(rel_file, custom_excludes) or is_ignored(rel_file, pos_spec, neg_spec):
                    continue

                try:
                    size = file_path.stat().st_size
                    if size > max_size:
                        if log_fn:
                            log_fn(f"فایل بزرگ نادیده گرفته شد: {rel_file} ({format_file_size(size)})", level="WARNING")
                        continue
                except OSError:
                    pass

                to_copy.append(rel_file)
                
        return to_copy

    def copy_file_with_stop(self, src_file_path: Path, dst_file_path: Path, 
                           stop_cb: Optional[Callable[[], bool]], log_fn=None) -> bool:
        """کپی فایل با قابلیت توقف"""
        dst_file_path.parent.mkdir(parents=True, exist_ok=True)
        
        try:
            with open(src_file_path, "rb") as fsrc, open(dst_file_path, "wb") as fdst:
                chunk_size = 1024 * 1024 * 4  # 4MB
                while True:
                    if stop_cb and stop_cb():
                        if log_fn:
                            log_fn(f"توقف درخواست شد. لغو کپی {src_file_path}", level="WARNING")
                        # حذف فایل ناقص
                        try:
                            if dst_file_path.exists():
                                dst_file_path.unlink()
                        except Exception:
                            pass
                        return False
                        
                    chunk = fsrc.read(chunk_size)
                    if not chunk:
                        break
                    fdst.write(chunk)
            return True
            
        except (OSError, IOError) as e:
            if log_fn:
                log_fn(f"خطا در کپی {src_file_path} -> {dst_file_path}: {e}", level="ERROR")
            try:
                if dst_file_path.exists():
                    dst_file_path.unlink()
            except Exception:
                pass
            return False

    def copy_project(self, src: Path, dst: Path, pos_spec, neg_spec, 
                    custom_excludes: List[str], log_fn=None, 
                    stop_cb: Optional[Callable[[], bool]] = None) -> bool:
        """کپی کامل یک پروژه"""
        if not src.exists():
            if log_fn:
                log_fn(f"مسیر مبدا {src} وجود ندارد.", level="ERROR")
            return False

        to_copy = self.collect_copy_list(src, pos_spec, neg_spec, custom_excludes, log_fn)
        total = len(to_copy)
        dst.mkdir(parents=True, exist_ok=True)

        if log_fn:
            log_fn(f"آماده‌سازی کپی پروژه: {src.name} -> {dst} ({total} فایل)", level="INFO")

        # تعریف تابع کارگر برای هر فایل
        def _copy_one(rel_file: str) -> bool:
            if stop_cb and stop_cb():
                return False
            src_file_path = src / Path(rel_file)
            dst_file_path = dst / Path(rel_file)
            ok = self.copy_file_with_stop(src_file_path, dst_file_path, stop_cb, log_fn=log_fn)
            if not ok and stop_cb and stop_cb():
                return False
            return ok

        # اجرای موازی یا سریالی
        if self.config.parallel_copy_enabled:
            max_workers = max(1, min(
                (os.cpu_count() or 2) * 2,
                self.config.max_parallel_workers
            ))
            
            try:
                with ThreadPoolExecutor(max_workers=max_workers) as executor:
                    futures = {executor.submit(_copy_one, rel): rel for rel in to_copy}
                    for f in as_completed(futures):
                        rel = futures[f]
                        ok = f.result()
                        if not ok:
                            if stop_cb and stop_cb():
                                if log_fn:
                                    log_fn("انتقال توسط کاربر متوقف شد.", "WARNING")
                                return False
                            if log_fn:
                                log_fn(f"خطا در کپی {rel}", "ERROR")
            except Exception as e:
                if log_fn:
                    log_fn(f"خطا در کپی موازی: {e}", "ERROR")
                return False
        else:
            # کپی سریالی
            for rel_file in to_copy:
                if stop_cb and stop_cb():
                    if log_fn:
                        log_fn("انتقال توسط کاربر متوقف شد.", "WARNING")
                    return False
                    
                src_file_path = src / Path(rel_file)
                dst_file_path = dst / Path(rel_file)
                ok = self.copy_file_with_stop(src_file_path, dst_file_path, stop_cb, log_fn=log_fn)
                if not ok:
                    return False
                if log_fn:
                    log_fn(f"کپی شد: {rel_file}", level="INFO")

        return True
