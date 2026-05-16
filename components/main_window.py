# components/main_window.py
import os
from pathlib import Path
from PyQt5 import QtCore, QtWidgets, QtGui

from .config_manager import ConfigManager
from .transfer_worker import TransferWorker
from .ui_styles import MODERN_WINDOWS_STYLE

class MainWindow(QtWidgets.QWidget):
    """پنجره اصلی برنامه"""
    
    def __init__(self):
        super().__init__()
        self.config = ConfigManager()
        self.worker = None
        self.init_ui()
        self._refresh_views()

    def init_ui(self):
        """راه‌اندازی رابط کاربری"""
        self.setWindowTitle("انتقال هوشمند پروژه - Smart Project Transfer")
        self.setMinimumSize(1200, 800)
        self.setWindowIcon(self.create_app_icon())
        
        layout = QtWidgets.QVBoxLayout(self)

        # بخش انتخاب مسیر مبدا و مقصد
        self._create_path_selection_section(layout)
        
        # بخش اصلی: درخت فایل‌ها + مدیریت Excludes
        self._create_main_section(layout)
        
        # بخش کنترل: دکمه‌های شروع/توقف
        self._create_control_section(layout)
        
        # نوار پیشرفت و وضعیت
        self._create_progress_section(layout)
        
        # منطقه لاگ
        self._create_log_section(layout)
        
        # اعمال استایل
        self.setStyleSheet(MODERN_WINDOWS_STYLE)
        
        # تنظیم tooltip ها
        self.tree.setToolTip("برای exclude کردن، روی هر مسیر کلیک راست کنید")
        
        # مرکز کردن پنجره
        self.center_window()

    def _create_path_selection_section(self, layout):
        """ایجاد بخش انتخاب مسیر"""
        io_layout = QtWidgets.QHBoxLayout()
        
        self.src_edit = QtWidgets.QLineEdit(self.config.default_src)
        self.src_btn = QtWidgets.QPushButton("انتخاب...")
        self.src_btn.clicked.connect(self.browse_src)

        self.dst_edit = QtWidgets.QLineEdit(self.config.default_dst)
        self.dst_btn = QtWidgets.QPushButton("انتخاب...")
        self.dst_btn.clicked.connect(self.browse_dst)

        io_layout.addWidget(QtWidgets.QLabel("مسیر مبدا:"))
        io_layout.addWidget(self.src_edit, stretch=1)
        io_layout.addWidget(self.src_btn)
        io_layout.addWidget(QtWidgets.QLabel("مسیر مقصد:"))
        io_layout.addWidget(self.dst_edit, stretch=1)
        io_layout.addWidget(self.dst_btn)

        layout.addLayout(io_layout)

    def _create_main_section(self, layout):
        """ایجاد بخش اصلی برنامه"""
        main_layout = QtWidgets.QHBoxLayout()

        # سمت چپ: درخت فایل‌ها
        left_frame = QtWidgets.QFrame()
        left_layout = QtWidgets.QVBoxLayout(left_frame)
        
        self.tree = QtWidgets.QTreeView()
        self.model = QtWidgets.QFileSystemModel()
        self.model.setRootPath(str(self.config.default_src))
        self.tree.setModel(self.model)
        self.tree.setRootIndex(self.model.index(str(self.config.default_src)))
        self.tree.setContextMenuPolicy(QtCore.Qt.CustomContextMenu)
        self.tree.customContextMenuRequested.connect(self.open_context_menu)
        self.tree.setColumnHidden(1, True)
        self.tree.setColumnHidden(2, True)
        self.tree.setColumnHidden(3, True)
        
        left_layout.addWidget(QtWidgets.QLabel("درخت فایل‌های مبدا (کلیک راست برای Exclude)"))
        left_layout.addWidget(self.tree)
        main_layout.addWidget(left_frame, 3)

        # سمت راست: مدیریت Excludes
        right_frame = QtWidgets.QFrame()
        right_layout = QtWidgets.QVBoxLayout(right_frame)

        excludes_group = QtWidgets.QGroupBox("فایل‌های Exclude شده (نسبت به مسیر مبدا)")
        excludes_layout = QtWidgets.QVBoxLayout(excludes_group)

        self.exclude_list = QtWidgets.QListWidget()
        self.refresh_excludes_list()

        self.ex_label = QtWidgets.QLineEdit()
        self.ex_label.setPlaceholderText("مسیر برای exclude کردن وارد کنید (مثال: cache/webpack/...)")

        add_btn = QtWidgets.QPushButton("اضافه کردن")
        add_btn.clicked.connect(self.add_exclude_from_input)

        remove_btn = QtWidgets.QPushButton("حذف انتخاب شده")
        remove_btn.clicked.connect(self.remove_selected_exclude)

        excludes_layout.addWidget(self.exclude_list)
        excludes_layout.addWidget(self.ex_label)
        excludes_layout.addWidget(add_btn)
        excludes_layout.addWidget(remove_btn)

        right_layout.addWidget(excludes_group)
        main_layout.addWidget(right_frame, 2)

        layout.addLayout(main_layout)

    def _create_control_section(self, layout):
        """ایجاد بخش کنترل"""
        ctrl_layout = QtWidgets.QHBoxLayout()
        
        self.start_btn = QtWidgets.QPushButton("شروع انتقال")
        self.start_btn.setObjectName("startBtn")
        self.start_btn.clicked.connect(self.start_transfer)
        
        self.stop_btn = QtWidgets.QPushButton("توقف انتقال")
        self.stop_btn.setObjectName("stopBtn")
        self.stop_btn.clicked.connect(self.stop_transfer)

        ctrl_layout.addWidget(self.start_btn)
        ctrl_layout.addWidget(self.stop_btn)
        ctrl_layout.addStretch()

        layout.addLayout(ctrl_layout)

    def _create_progress_section(self, layout):
        """ایجاد بخش پیشرفت"""
        self.progress = QtWidgets.QProgressBar()
        self.progress.setValue(0)
        layout.addWidget(self.progress)

        self.status_label = QtWidgets.QLabel("آماده")
        layout.addWidget(self.status_label)

    def _create_log_section(self, layout):
        """ایجاد بخش لاگ"""
        self.log_area = QtWidgets.QTextBrowser()
        self.log_area.setOpenExternalLinks(False)
        self.log_area.anchorClicked.connect(self.handle_log_anchor)
        self.log_area.setReadOnly(True)
        self.log_area.setFont(QtGui.QFont("Consolas", 10))
        layout.addWidget(self.log_area)

    def create_app_icon(self):
        """ایجاد آیکون برنامه"""
        pixmap = QtGui.QPixmap(32, 32)
        pixmap.fill(QtCore.Qt.transparent)
        
        painter = QtGui.QPainter(pixmap)
        painter.setRenderHint(QtGui.QPainter.Antialiasing)
        
        # رسم آیکون ساده
        painter.setBrush(QtGui.QBrush(QtGui.QColor("#0078d4")))
        painter.setPen(QtGui.QPen(QtGui.QColor("#005a9e"), 2))
        painter.drawRoundedRect(4, 4, 24, 24, 4, 4)
        
        # رسم فلش انتقال
        painter.setPen(QtGui.QPen(QtGui.QColor("white"), 3))
        painter.drawLine(10, 16, 22, 16)
        painter.drawLine(18, 12, 22, 16)
        painter.drawLine(18, 20, 22, 16)
        
        painter.end()
        return QtGui.QIcon(pixmap)

    def center_window(self):
        """قرار دادن پنجره در مرکز صفحه"""
        screen = QtWidgets.QApplication.desktop().screenGeometry()
        size = self.geometry()
        self.move(
            (screen.width() - size.width()) // 2,
            (screen.height() - size.height()) // 2
        )

    def _refresh_views(self):
        """بارگذاری مجدد از Config و بروزرسانی UI"""
        self.config.load()
        self.src_edit.setText(self.config.default_src)
        self.dst_edit.setText(self.config.default_dst)

        self.model.setRootPath(str(self.config.default_src))
        self.tree.setRootIndex(self.model.index(str(self.config.default_src)))

        self.refresh_excludes_list()
        self.stop_btn.setEnabled(False)
        self.start_btn.setEnabled(True)

    def refresh_excludes_list(self):
        """بروزرسانی لیست excludes"""
        self.exclude_list.clear()
        for ex in self.config.get_excludes():
            self.exclude_list.addItem(ex)

        if self.config.default_src:
            self.model.setRootPath(self.config.default_src)
            self.tree.setRootIndex(self.model.index(self.config.default_src))

    def _log(self, message: str, level: str = "INFO"):
        """اضافه کردن پیام به لاگ"""
        self.log_area.append(f"<div>[{level}] {message}</div>")

    def handle_log_anchor(self, url: QtCore.QUrl):
        """هندلر کلیک روی لینک‌های لاگ"""
        if url.scheme() == "exclude":
            path = url.path()
            if path.startswith("/"):
                path = path[1:]
            if path:
                self.config.add_exclude(path)
                self.refresh_excludes_list()
                self._log(f"از طریق لاگ exclude شد: {path}", "INFO")

    def browse_src(self):
        """انتخاب پوشه مبدا"""
        path = QtWidgets.QFileDialog.getExistingDirectory(
            self, "انتخاب پوشه مبدا", 
            self.src_edit.text() or self.config.default_src
        )
        if path:
            self.src_edit.setText(path)
            self.config.default_src = path
            self.config.save()
            self.model.setRootPath(path)
            self.tree.setRootIndex(self.model.index(path))
            self._refresh_views()

    def browse_dst(self):
        """انتخاب پوشه مقصد"""
        path = QtWidgets.QFileDialog.getExistingDirectory(
            self, "انتخاب پوشه مقصد", 
            self.dst_edit.text() or self.config.default_dst
        )
        if path:
            self.dst_edit.setText(path)
            self.config.default_dst = path
            self.config.save()
            self._refresh_views()

    def clear_log(self):
        """پاک کردن لاگ"""
        self.log_area.clear()

    def open_context_menu(self, position):
        """باز کردن منوی کلیک راست"""
        index = self.tree.indexAt(position)
        if not index.isValid():
            return
            
        path = self.model.filePath(index)
        root = str(self.config.default_src)
        
        try:
            rel = os.path.relpath(path, root)
        except Exception:
            return
            
        if rel.startswith(".."):
            return
            
        rel = rel.replace("\\", "/")
        menu = QtWidgets.QMenu(self)
        action = menu.addAction(f"Exclude کردن این مسیر: {rel}")
        action.triggered.connect(lambda: self.add_exclude(rel))
        menu.exec_(self.tree.viewport().mapToGlobal(position))

    def add_exclude(self, rel_path: str):
        """اضافه کردن مسیر به exclude"""
        self.config.add_exclude(rel_path)
        self.refresh_excludes_list()
        self._log(f"Exclude شد: {rel_path}", "INFO")

    def add_exclude_from_input(self):
        """اضافه کردن exclude از input"""
        rel = self.ex_label.text().strip()
        if not rel:
            return
        self.config.add_exclude(rel)
        self.ex_label.clear()
        self.refresh_excludes_list()
        self._log(f"Exclude شد: {rel}", "INFO")

    def remove_selected_exclude(self):
        """حذف exclude انتخاب شده"""
        item = self.exclude_list.currentItem()
        if not item:
            return
        rel = item.text()
        self.config.remove_exclude(rel)
        self.refresh_excludes_list()
        self._log(f"حذف exclude: {rel}", "INFO")

    def start_transfer(self):
        """شروع عملیات انتقال"""
        if self.active_worker():
            QtWidgets.QMessageBox.information(self, "اطلاع", "یک عملیات انتقال در حال اجرا است.")
            return

        src_root = Path(self.src_edit.text()).resolve()
        dst_root = Path(self.dst_edit.text()).resolve()

        if not src_root.exists() or not src_root.is_dir():
            QtWidgets.QMessageBox.critical(
                self, "خطا", 
                f"پوشه مبدا '{src_root}' وجود ندارد یا یک پوشه نیست."
            )
            return
            
        dst_root.mkdir(parents=True, exist_ok=True)

        self.start_btn.setEnabled(False)
        self.stop_btn.setEnabled(True)
        self.clear_log()
        self.status_label.setText("در حال اجرا...")
        self.progress.setValue(0)

        self.worker = TransferWorker(src_root, dst_root, self.config)
        self.worker.log_signal.connect(self._log)
        self.worker.progress_signal.connect(self.update_progress)
        self.worker.finished_signal.connect(self.on_finished)
        self.worker.start()

    def stop_transfer(self):
        """توقف عملیات انتقال"""
        if self.active_worker():
            self.worker.stop()
            self.log_area.append("<div>[WARNING] درخواست توقف توسط کاربر.</div>")

    def active_worker(self):
        """بررسی فعال بودن worker"""
        return self.worker is not None and self.worker.isRunning()

    def update_progress(self, value: float):
        """بروزرسانی نوار پیشرفت"""
        self.progress.setValue(int(value))

    def on_finished(self):
        """پایان عملیات انتقال"""
        self.status_label.setText("تکمیل شد")
        self.start_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)
