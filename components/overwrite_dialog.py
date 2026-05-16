# components/overwrite_dialog.py
from PyQt5 import QtCore, QtWidgets, QtGui
from pathlib import Path
from typing import Tuple

class OverwriteDialog(QtWidgets.QDialog):
    """دیالوگ انتخاب overwrite یا skip برای فایل‌های موجود"""
    
    def __init__(self, src_file: Path, dst_file: Path, parent=None):
        super().__init__(parent)
        self.src_file = src_file
        self.dst_file = dst_file
        self.result_action = "cancel"  # "overwrite", "skip", "cancel"
        self.apply_to_all = False
        
        self.init_ui()
        
    def init_ui(self):
        """راه‌اندازی رابط کاربری"""
        self.setWindowTitle("فایل موجود است")
        self.setModal(True)
        self.setFixedSize(500, 300)
        
        layout = QtWidgets.QVBoxLayout(self)
        
        # آیکون هشدار و پیام اصلی
        header_layout = QtWidgets.QHBoxLayout()
        
        # آیکون
        icon_label = QtWidgets.QLabel()
        icon = self.style().standardIcon(QtWidgets.QStyle.SP_MessageBoxWarning)
        icon_label.setPixmap(icon.pixmap(48, 48))
        header_layout.addWidget(icon_label)
        
        # متن پیام
        message_layout = QtWidgets.QVBoxLayout()
        title_label = QtWidgets.QLabel("فایل در مقصد وجود دارد!")
        title_label.setFont(QtGui.QFont("Segoe UI", 12, QtGui.QFont.Bold))
        
        file_label = QtWidgets.QLabel(f"فایل: {self.dst_file.name}")
        file_label.setWordWrap(True)
        
        message_layout.addWidget(title_label)
        message_layout.addWidget(file_label)
        header_layout.addLayout(message_layout)
        
        layout.addLayout(header_layout)
        
        # جزئیات فایل‌ها
        details_group = QtWidgets.QGroupBox("جزئیات فایل‌ها")
        details_layout = QtWidgets.QGridLayout(details_group)
        
        # فایل مبدا
        details_layout.addWidget(QtWidgets.QLabel("فایل مبدا:"), 0, 0)
        src_info = self._get_file_info(self.src_file)
        details_layout.addWidget(QtWidgets.QLabel(src_info), 0, 1)
        
        # فایل مقصد
        details_layout.addWidget(QtWidgets.QLabel("فایل مقصد:"), 1, 0)
        dst_info = self._get_file_info(self.dst_file)
        details_layout.addWidget(QtWidgets.QLabel(dst_info), 1, 1)
        
        layout.addWidget(details_group)
        
        # چک‌باکس برای اعمال به همه
        self.apply_all_checkbox = QtWidgets.QCheckBox("این انتخاب را برای همه فایل‌های مشابه اعمال کن")
        layout.addWidget(self.apply_all_checkbox)
        
        # دکمه‌ها
        button_layout = QtWidgets.QHBoxLayout()
        
        overwrite_btn = QtWidgets.QPushButton("بازنویسی (Overwrite)")
        overwrite_btn.clicked.connect(self._overwrite_clicked)
        overwrite_btn.setStyleSheet("QPushButton { background-color: #d13438; color: white; }")
        
        skip_btn = QtWidgets.QPushButton("رد کردن (Skip)")
        skip_btn.clicked.connect(self._skip_clicked)
        skip_btn.setStyleSheet("QPushButton { background-color: #0078d4; color: white; }")
        
        cancel_btn = QtWidgets.QPushButton("لغو")
        cancel_btn.clicked.connect(self._cancel_clicked)
        
        button_layout.addWidget(overwrite_btn)
        button_layout.addWidget(skip_btn)
        button_layout.addWidget(cancel_btn)
        
        layout.addLayout(button_layout)
        
        # تنظیم فوکوس روی دکمه Skip
        skip_btn.setFocus()
        
    def _get_file_info(self, file_path: Path) -> str:
        """دریافت اطلاعات فایل"""
        try:
            stat = file_path.stat()
            size = self._format_size(stat.st_size)
            from datetime import datetime
            modified = datetime.fromtimestamp(stat.st_mtime).strftime("%Y/%m/%d %H:%M")
            return f"اندازه: {size}, تاریخ تغییر: {modified}"
        except Exception:
            return "اطلاعات در دسترس نیست"
    
    def _format_size(self, size_bytes: int) -> str:
        """فرمت کردن اندازه فایل"""
        if size_bytes < 1024:
            return f"{size_bytes} B"
        elif size_bytes < 1024 * 1024:
            return f"{size_bytes / 1024:.1f} KB"
        elif size_bytes < 1024 * 1024 * 1024:
            return f"{size_bytes / (1024 * 1024):.1f} MB"
        else:
            return f"{size_bytes / (1024 * 1024 * 1024):.1f} GB"
    
    def _overwrite_clicked(self):
        """کلیک روی دکمه overwrite"""
        self.result_action = "overwrite"
        self.apply_to_all = self.apply_all_checkbox.isChecked()
        self.accept()
    
    def _skip_clicked(self):
        """کلیک روی دکمه skip"""
        self.result_action = "skip"
        self.apply_to_all = self.apply_all_checkbox.isChecked()
        self.accept()
    
    def _cancel_clicked(self):
        """کلیک روی دکمه cancel"""
        self.result_action = "cancel"
        self.apply_to_all = False
        self.reject()
    
    def get_result(self) -> Tuple[str, bool]:
        """دریافت نتیجه انتخاب کاربر"""
        return self.result_action, self.apply_to_all

def show_overwrite_dialog(src_file: Path, dst_file: Path, parent=None) -> Tuple[str, bool]:
    """نمایش دیالوگ overwrite و دریافت نتیجه"""
    dialog = OverwriteDialog(src_file, dst_file, parent)
    result = dialog.exec_()
    
    if result == QtWidgets.QDialog.Accepted:
        return dialog.get_result()
    else:
        return "cancel", False
