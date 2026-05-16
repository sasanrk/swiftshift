# components/transfer_worker.py
from PyQt5 import QtCore
from pathlib import Path

from .config_manager import ConfigManager
from .file_transfer import FileTransfer
from .utils import load_gitignore_specs

class TransferWorker(QtCore.QThread):
    """Worker thread برای انجام عملیات انتقال فایل‌ها"""
    
    log_signal = QtCore.pyqtSignal(str, str)        # message, level
    progress_signal = QtCore.pyqtSignal(float)      # درصد
    finished_signal = QtCore.pyqtSignal()

    def __init__(self, src_root: Path, dst_root: Path, config: ConfigManager):
        super().__init__()
        self.src_root = src_root
        self.dst_root = dst_root
        self.config = config
        self.file_transfer = FileTransfer(config)
        self._running = True
        self._stop_requested = False

    def log(self, message: str, level: str = "INFO"):
        """ارسال پیام لاگ"""
        self.log_signal.emit(message, level)

    def stop(self):
        """درخواست توقف عملیات"""
        self._stop_requested = True

    def run(self):
        """اجرای عملیات انتقال"""
        self._stop_requested = False
        projects = [p for p in self.src_root.iterdir() if p.is_dir()]
        total = len(projects)
        
        if total == 0:
            self.log("هیچ پوشه پروژه‌ای در مسیر مبدا یافت نشد.", "WARNING")
            self.finished_signal.emit()
            return

        idx = 0
        for project in projects:
            if self._stop_requested:
                self.log("انتقال توسط کاربر متوقف شد.", "WARNING")
                break
                
            idx += 1
            self.log(f"پردازش پروژه: {project.name}", "INFO")
            
            # بارگذاری تنظیمات gitignore
            pos_spec, neg_spec = load_gitignore_specs(project)
            dst_project_path = self.dst_root / project.name
            
            if dst_project_path.exists():
                self.log(f"مقصد {dst_project_path} از قبل وجود دارد. فایل‌ها بازنویسی می‌شوند...", "WARNING")

            # تابع callback برای توقف سریع
            stop_cb = lambda: self._stop_requested

            # انجام کپی
            ok = self.file_transfer.copy_project(
                project, 
                dst_project_path, 
                pos_spec, 
                neg_spec,
                list(self.config.get_excludes()),
                log_fn=self.log,
                stop_cb=stop_cb
            )

            if ok:
                self.log(f"کپی پروژه تکمیل شد: {project.name}", "INFO")
            else:
                if self._stop_requested:
                    self.log(f"کپی پروژه متوقف شد: {project.name}", "WARNING")
                else:
                    self.log(f"کپی پروژه با مشکل تکمیل شد: {project.name}", "WARNING")

            # اگر استاپ شده بود، حلقه را متوقف کن
            if self._stop_requested:
                break

            self.progress_signal.emit((idx / total) * 100)

        self.finished_signal.emit()
