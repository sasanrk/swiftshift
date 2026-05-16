#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Smart Project Transfer - انتقال هوشمند پروژه‌ها
نقطه ورود اصلی برنامه
"""

import sys
from PyQt5 import QtWidgets

from components import MainWindow

def main():
    """تابع اصلی برنامه"""
    app = QtWidgets.QApplication(sys.argv)
    
    # تنظیم اطلاعات برنامه
    app.setApplicationName("Smart Project Transfer")
    app.setApplicationVersion("2.0.0")
    app.setOrganizationName("Smart Transfer")
    
    # ایجاد و نمایش پنجره اصلی
    window = MainWindow()
    window.show()
    
    # اجرای برنامه
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()
