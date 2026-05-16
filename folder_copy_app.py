#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
اپلیکیشن کپی فایل‌های خاص
برنامه‌ای برای پیدا کردن و کپی کردن فایل‌های خاص (مثل .idb، .git) از پروژه‌ها
"""

import sys
import os
import shutil
import threading
import glob
from pathlib import Path
from PyQt5.QtWidgets import (QApplication, QMainWindow, QVBoxLayout, QHBoxLayout, 
                            QWidget, QPushButton, QLabel, QLineEdit, QFileDialog,
                            QListWidget, QProgressBar, QTextEdit, QMessageBox,
                            QCheckBox, QGroupBox, QSplitter, QListWidgetItem,
                            QComboBox, QSpinBox, QTabWidget, QTreeWidget, QTreeWidgetItem)
from PyQt5.QtCore import Qt, QThread, pyqtSignal, QTimer
from PyQt5.QtGui import QFont, QIcon, QPalette, QColor

class FileSearchWorker(QThread):
    """Thread برای جستجوی فایل‌های خاص"""
    file_found = pyqtSignal(str, str)  # file_path, project_name
    progress_updated = pyqtSignal(int)
    status_updated = pyqtSignal(str)
    finished = pyqtSignal(bool, str)
    
    def __init__(self, source_path, file_patterns, max_depth=3):
        super().__init__()
        self.source_path = source_path
        self.file_patterns = file_patterns
        self.max_depth = max_depth
        self.is_cancelled = False
        
    def run(self):
        try:
            found_files = []
            self.status_updated.emit("در حال جستجوی فایل‌ها...")
            
            # جستجو در پوشه اصلی و زیرپوشه‌ها
            for root, dirs, files in os.walk(self.source_path):
                if self.is_cancelled:
                    break
                    
                # محدود کردن عمق جستجو
                level = root.replace(self.source_path, '').count(os.sep)
                if level >= self.max_depth:
                    dirs[:] = []
                    continue
                
                project_name = os.path.basename(root) if root != self.source_path else "Root"
                
                # جستجو برای هر پترن
                for pattern in self.file_patterns:
                    if pattern.startswith('.'):
                        # جستجوی پوشه‌های مخفی مثل .git
                        if pattern[1:] in [d for d in dirs if d.startswith('.')]:
                            folder_path = os.path.join(root, pattern)
                            if os.path.exists(folder_path):
                                found_files.append((folder_path, project_name, 'folder'))
                                self.file_found.emit(folder_path, project_name)
                    else:
                        # جستجوی فایل‌ها
                        for file in files:
                            if file.endswith(pattern) or pattern in file:
                                file_path = os.path.join(root, file)
                                found_files.append((file_path, project_name, 'file'))
                                self.file_found.emit(file_path, project_name)
                
                # به‌روزرسانی پیشرفت
                progress = min(90, len(found_files) * 2)
                self.progress_updated.emit(progress)
            
            self.progress_updated.emit(100)
            if not self.is_cancelled:
                self.finished.emit(True, f"{len(found_files)} فایل/پوشه پیدا شد")
            else:
                self.finished.emit(False, "جستجو لغو شد")
                
        except Exception as e:
            self.finished.emit(False, f"خطا در جستجو: {str(e)}")
    
    def cancel(self):
        self.is_cancelled = True

class FileCopyWorker(QThread):
    """Thread برای کپی کردن فایل‌ها در پس‌زمینه"""
    progress_updated = pyqtSignal(int)
    status_updated = pyqtSignal(str)
    finished = pyqtSignal(bool, str)
    
    def __init__(self, selected_files, destination_path, preserve_structure=False):
        super().__init__()
        self.selected_files = selected_files
        self.destination_path = destination_path
        self.preserve_structure = preserve_structure
        self.is_cancelled = False
        
    def run(self):
        try:
            total_files = len(self.selected_files)
            
            for i, (file_path, project_name, file_type) in enumerate(self.selected_files):
                if self.is_cancelled:
                    break
                    
                file_name = os.path.basename(file_path)
                
                if self.preserve_structure:
                    # حفظ ساختار پوشه‌ها
                    dest_path = os.path.join(self.destination_path, project_name, file_name)
                    os.makedirs(os.path.dirname(dest_path), exist_ok=True)
                else:
                    # کپی مستقیم
                    dest_path = os.path.join(self.destination_path, f"{project_name}_{file_name}")
                
                self.status_updated.emit(f"در حال کپی: {file_name}")
                
                if file_type == 'folder':
                    if os.path.exists(dest_path):
                        shutil.rmtree(dest_path)
                    shutil.copytree(file_path, dest_path)
                else:
                    if os.path.exists(dest_path):
                        os.remove(dest_path)
                    shutil.copy2(file_path, dest_path)
                
                progress = int((i + 1) / total_files * 100)
                self.progress_updated.emit(progress)
                
            if not self.is_cancelled:
                self.finished.emit(True, "کپی با موفقیت انجام شد!")
            else:
                self.finished.emit(False, "کپی لغو شد")
                
        except Exception as e:
            self.finished.emit(False, f"خطا در کپی: {str(e)}")
    
    def cancel(self):
        self.is_cancelled = True

class SpecialFileCopyApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.source_path = ""
        self.destination_path = ""
        self.found_files = []  # (file_path, project_name, file_type)
        self.search_worker = None
        self.copy_worker = None
        self.init_ui()
        self.apply_styles()
        
    def init_ui(self):
        """راه‌اندازی رابط کاربری"""
        self.setWindowTitle("کپی فایل‌های خاص - Smart File Copy")
        self.setGeometry(100, 100, 1000, 800)
        
        # Widget اصلی
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Layout اصلی
        main_layout = QVBoxLayout(central_widget)
        
        # عنوان
        title_label = QLabel("اپلیکیشن کپی فایل‌های خاص")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setFont(QFont("Tahoma", 16, QFont.Bold))
        main_layout.addWidget(title_label)
        
        # Tab Widget
        tab_widget = QTabWidget()
        main_layout.addWidget(tab_widget)
        
        # تب جستجو
        search_tab = self.create_search_tab()
        tab_widget.addTab(search_tab, "جستجو")
        
        # تب نتایج
        results_tab = self.create_results_tab()
        tab_widget.addTab(results_tab, "نتایج")
        
        # تب کپی
        copy_tab = self.create_copy_tab()
        tab_widget.addTab(copy_tab, "کپی")
        
        # پنل پایین - پیشرفت و لاگ
        bottom_panel = self.create_progress_panel()
        main_layout.addWidget(bottom_panel)
        
    def create_search_tab(self):
        """ایجاد تب جستجو"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # انتخاب پوشه مبدا
        source_group = QGroupBox("پوشه مبدا")
        source_layout = QVBoxLayout(source_group)
        
        source_path_layout = QHBoxLayout()
        source_label = QLabel("مسیر جستجو:")
        self.source_line_edit = QLineEdit()
        self.source_line_edit.setPlaceholderText("مسیر پوشه‌ای که می‌خواهید در آن جستجو کنید...")
        source_browse_btn = QPushButton("انتخاب")
        source_browse_btn.clicked.connect(self.select_source_path)
        
        source_path_layout.addWidget(source_label)
        source_path_layout.addWidget(self.source_line_edit)
        source_path_layout.addWidget(source_browse_btn)
        source_layout.addLayout(source_path_layout)
        
        layout.addWidget(source_group)
        
        # تنظیمات جستجو
        search_group = QGroupBox("تنظیمات جستجو")
        search_layout = QVBoxLayout(search_group)
        
        # انواع فایل
        file_types_layout = QHBoxLayout()
        file_types_label = QLabel("انواع فایل:")
        self.file_types_combo = QComboBox()
        self.file_types_combo.setEditable(True)
        self.file_types_combo.addItems([
            ".idb,.i64,.id0,.id1,.id2,.nam,.til",  # IDA Pro files
            ".git",  # Git folder
            ".vscode,.idea",  # IDE folders
            ".exe,.dll,.so",  # Executable files
            ".db,.sqlite,.sqlite3",  # Database files
            ".log,.txt",  # Log files
            "custom"  # Custom pattern
        ])
        
        file_types_layout.addWidget(file_types_label)
        file_types_layout.addWidget(self.file_types_combo)
        search_layout.addLayout(file_types_layout)
        
        # عمق جستجو
        depth_layout = QHBoxLayout()
        depth_label = QLabel("عمق جستجو:")
        self.depth_spin = QSpinBox()
        self.depth_spin.setMinimum(1)
        self.depth_spin.setMaximum(10)
        self.depth_spin.setValue(3)
        
        depth_layout.addWidget(depth_label)
        depth_layout.addWidget(self.depth_spin)
        depth_layout.addStretch()
        search_layout.addLayout(depth_layout)
        
        layout.addWidget(search_group)
        
        # دکمه جستجو
        self.search_btn = QPushButton("شروع جستجو")
        self.search_btn.clicked.connect(self.start_search)
        self.search_btn.setEnabled(False)
        layout.addWidget(self.search_btn)
        
        self.cancel_search_btn = QPushButton("لغو جستجو")
        self.cancel_search_btn.clicked.connect(self.cancel_search)
        self.cancel_search_btn.setEnabled(False)
        layout.addWidget(self.cancel_search_btn)
        
        return widget
        
    def create_results_tab(self):
        """ایجاد تب نتایج"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # لیست فایل‌های پیدا شده
        self.results_tree = QTreeWidget()
        self.results_tree.setHeaderLabels(["فایل/پوشه", "پروژه", "مسیر کامل"])
        self.results_tree.setSelectionMode(QTreeWidget.ExtendedSelection)
        layout.addWidget(self.results_tree)
        
        # دکمه‌های مدیریت
        btn_layout = QHBoxLayout()
        select_all_btn = QPushButton("انتخاب همه")
        select_all_btn.clicked.connect(self.select_all_results)
        btn_layout.addWidget(select_all_btn)
        
        clear_selection_btn = QPushButton("پاک کردن انتخاب")
        clear_selection_btn.clicked.connect(self.clear_selection)
        btn_layout.addWidget(clear_selection_btn)
        
        layout.addLayout(btn_layout)
        return widget
        
    def create_copy_tab(self):
        """ایجاد تب کپی"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # انتخاب مقصد
        dest_group = QGroupBox("مسیر مقصد")
        dest_layout = QVBoxLayout(dest_group)
        
        dest_path_layout = QHBoxLayout()
        dest_label = QLabel("مسیر مقصد:")
        self.dest_line_edit = QLineEdit()
        self.dest_line_edit.setPlaceholderText("مسیر مقصد را انتخاب کنید...")
        dest_browse_btn = QPushButton("انتخاب")
        dest_browse_btn.clicked.connect(self.select_destination)
        
        dest_path_layout.addWidget(dest_label)
        dest_path_layout.addWidget(self.dest_line_edit)
        dest_path_layout.addWidget(dest_browse_btn)
        dest_layout.addLayout(dest_path_layout)
        
        layout.addWidget(dest_group)
        
        # تنظیمات کپی
        settings_group = QGroupBox("تنظیمات کپی")
        settings_layout = QVBoxLayout(settings_group)
        
        self.preserve_structure_check = QCheckBox("حفظ ساختار پوشه‌ها")
        settings_layout.addWidget(self.preserve_structure_check)
        
        self.overwrite_check = QCheckBox("بازنویسی فایل‌های موجود")
        self.overwrite_check.setChecked(True)
        settings_layout.addWidget(self.overwrite_check)
        
        layout.addWidget(settings_group)
        
        # دکمه‌های کپی
        copy_layout = QVBoxLayout()
        
        self.copy_btn = QPushButton("شروع کپی")
        self.copy_btn.clicked.connect(self.start_copy)
        self.copy_btn.setEnabled(False)
        copy_layout.addWidget(self.copy_btn)
        
        self.cancel_copy_btn = QPushButton("لغو کپی")
        self.cancel_copy_btn.clicked.connect(self.cancel_copy)
        self.cancel_copy_btn.setEnabled(False)
        copy_layout.addWidget(self.cancel_copy_btn)
        
        layout.addLayout(copy_layout)
        return widget
        """ایجاد پنل انتخاب مقصد و عملیات"""
        group = QGroupBox("مقصد و عملیات")
        layout = QVBoxLayout(group)
        
        # انتخاب مقصد
        dest_layout = QHBoxLayout()
        dest_label = QLabel("مسیر مقصد:")
        self.dest_line_edit = QLineEdit()
        self.dest_line_edit.setPlaceholderText("مسیر مقصد را انتخاب کنید...")
        dest_browse_btn = QPushButton("انتخاب")
        dest_browse_btn.clicked.connect(self.select_destination)
        
        dest_layout.addWidget(dest_label)
        dest_layout.addWidget(self.dest_line_edit)
        dest_layout.addWidget(dest_browse_btn)
        layout.addLayout(dest_layout)
        
        # تنظیمات
        settings_group = QGroupBox("تنظیمات")
        settings_layout = QVBoxLayout(settings_group)
        
        self.overwrite_check = QCheckBox("بازنویسی پوشه‌های موجود")
        self.overwrite_check.setChecked(True)
        settings_layout.addWidget(self.overwrite_check)
        
        self.create_backup_check = QCheckBox("ایجاد پشتیبان قبل از بازنویسی")
        settings_layout.addWidget(self.create_backup_check)
        
        layout.addWidget(settings_group)
        
        # دکمه‌های عملیات
        action_layout = QVBoxLayout()
        
        self.copy_btn = QPushButton("شروع کپی")
        self.copy_btn.clicked.connect(self.start_copy)
        self.copy_btn.setEnabled(False)
        action_layout.addWidget(self.copy_btn)
        
        self.cancel_btn = QPushButton("لغو کپی")
        self.cancel_btn.clicked.connect(self.cancel_copy)
        self.cancel_btn.setEnabled(False)
        action_layout.addWidget(self.cancel_btn)
        
        layout.addLayout(action_layout)
        
        return group
        
    def create_progress_panel(self):
        """ایجاد پنل پیشرفت و لاگ"""
        group = QGroupBox("پیشرفت و وضعیت")
        layout = QVBoxLayout(group)
        
        # نوار پیشرفت
        progress_layout = QHBoxLayout()
        progress_label = QLabel("پیشرفت:")
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        
        progress_layout.addWidget(progress_label)
        progress_layout.addWidget(self.progress_bar)
        layout.addLayout(progress_layout)
        
        # وضعیت فعلی
        self.status_label = QLabel("آماده برای کپی...")
        layout.addWidget(self.status_label)
        
        # لاگ عملیات
        self.log_text = QTextEdit()
        self.log_text.setMaximumHeight(150)
        self.log_text.setPlaceholderText("لاگ عملیات اینجا نمایش داده می‌شود...")
        layout.addWidget(self.log_text)
        
        return group
        
    def apply_styles(self):
        """اعمال استایل‌ها"""
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f5f5f5;
            }
            QGroupBox {
                font-weight: bold;
                border: 2px solid #cccccc;
                border-radius: 5px;
                margin-top: 1ex;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
            }
            QPushButton {
                background-color: #4CAF50;
                border: none;
                color: white;
                padding: 8px 16px;
                text-align: center;
                font-size: 12px;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QPushButton:pressed {
                background-color: #3d8b40;
            }
            QPushButton:disabled {
                background-color: #cccccc;
                color: #666666;
            }
            QLineEdit {
                padding: 5px;
                border: 1px solid #ddd;
                border-radius: 3px;
            }
            QListWidget {
                border: 1px solid #ddd;
                border-radius: 3px;
                background-color: white;
            }
            QProgressBar {
                border: 1px solid #ddd;
                border-radius: 3px;
                text-align: center;
            }
            QProgressBar::chunk {
                background-color: #4CAF50;
                border-radius: 2px;
            }
        """)
        
    def select_source_folder(self):
        """انتخاب یک پوشه مبدا"""
        folder = QFileDialog.getExistingDirectory(self, "انتخاب پوشه مبدا")
        if folder:
            self.add_source_folder(folder)
            
    def select_multiple_folders(self):
        """انتخاب چندین پوشه مبدا"""
        dialog = QFileDialog()
        dialog.setFileMode(QFileDialog.Directory)
        dialog.setOption(QFileDialog.DontUseNativeDialog, True)
        
        # تنظیم برای انتخاب چندین پوشه
        file_view = dialog.findChild(QListWidget, 'listView')
        if file_view:
            file_view.setSelectionMode(QListWidget.MultiSelection)
            
        if dialog.exec_():
            folders = dialog.selectedFiles()
            for folder in folders:
                self.add_source_folder(folder)
                
    def add_source_folder(self, folder_path):
        """اضافه کردن پوشه به لیست مبدا"""
        if folder_path not in self.source_folders:
            self.source_folders.append(folder_path)
            item = QListWidgetItem(folder_path)
            self.source_list.addItem(item)
            self.log_message(f"پوشه اضافه شد: {folder_path}")
            self.update_copy_button_state()
            
    def remove_selected_source(self):
        """حذف پوشه انتخابی از لیست"""
        current_row = self.source_list.currentRow()
        if current_row >= 0:
            removed_folder = self.source_folders.pop(current_row)
            self.source_list.takeItem(current_row)
            self.log_message(f"پوشه حذف شد: {removed_folder}")
            self.update_copy_button_state()
            
    def clear_source_list(self):
        """پاک کردن تمام پوشه‌ها از لیست"""
        self.source_folders.clear()
        self.source_list.clear()
        self.log_message("تمام پوشه‌ها از لیست حذف شدند")
        self.update_copy_button_state()
        
    def select_destination(self):
        """انتخاب مسیر مقصد"""
        folder = QFileDialog.getExistingDirectory(self, "انتخاب مسیر مقصد")
        if folder:
            self.destination_path = folder
            self.dest_line_edit.setText(folder)
            self.log_message(f"مسیر مقصد انتخاب شد: {folder}")
            self.update_copy_button_state()
            
    def update_copy_button_state(self):
        """به‌روزرسانی وضعیت دکمه کپی"""
        can_copy = len(self.source_folders) > 0 and self.destination_path
        self.copy_btn.setEnabled(can_copy)
        
    def start_copy(self):
        """شروع عملیات کپی"""
        if not self.source_folders or not self.destination_path:
            QMessageBox.warning(self, "خطا", "لطفاً پوشه‌های مبدا و مقصد را انتخاب کنید")
            return
            
        # بررسی وجود مقصد
        if not os.path.exists(self.destination_path):
            try:
                os.makedirs(self.destination_path)
            except Exception as e:
                QMessageBox.critical(self, "خطا", f"نمی‌توان مسیر مقصد را ایجاد کرد: {str(e)}")
                return
                
        # شروع کپی در thread جداگانه
        self.copy_worker = FolderCopyWorker(self.source_folders, self.destination_path)
        self.copy_worker.progress_updated.connect(self.update_progress)
        self.copy_worker.status_updated.connect(self.update_status)
        self.copy_worker.finished.connect(self.copy_finished)
        
        self.copy_worker.start()
        
        # تغییر وضعیت UI
        self.copy_btn.setEnabled(False)
        self.cancel_btn.setEnabled(True)
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)
        
        self.log_message("شروع عملیات کپی...")
        
    def cancel_copy(self):
        """لغو عملیات کپی"""
        if self.copy_worker and self.copy_worker.isRunning():
            self.copy_worker.cancel()
            self.log_message("درخواست لغو ارسال شد...")
            
    def update_progress(self, value):
        """به‌روزرسانی نوار پیشرفت"""
        self.progress_bar.setValue(value)
        
    def update_status(self, message):
        """به‌روزرسانی وضعیت"""
        self.status_label.setText(message)
        self.log_message(message)
        
    def copy_finished(self, success, message):
        """پایان عملیات کپی"""
        self.progress_bar.setVisible(False)
        self.copy_btn.setEnabled(True)
        self.cancel_btn.setEnabled(False)
        
        if success:
            self.status_label.setText("کپی با موفقیت انجام شد!")
            QMessageBox.information(self, "موفقیت", message)
        else:
            self.status_label.setText("کپی با خطا مواجه شد")
            QMessageBox.warning(self, "خطا", message)
            
        self.log_message(message)
        self.update_copy_button_state()
        
    def log_message(self, message):
        """اضافه کردن پیام به لاگ"""
        from datetime import datetime
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_text.append(f"[{timestamp}] {message}")

def main():
    app = QApplication(sys.argv)
    
    # تنظیم فونت فارسی
    app.setFont(QFont("Tahoma", 9))
    
    # تنظیم راست به چپ
    app.setLayoutDirection(Qt.RightToLeft)
    
    window = FolderCopyApp()
    window.show()
    
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()
