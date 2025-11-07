#!/usr/bin/env python3
import sys
import os
import json
import time
import subprocess
import threading

import requests
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QLineEdit, QPushButton, QToolBar, QVBoxLayout,
    QWidget, QAction, QHBoxLayout, QTabWidget, QProgressBar, QLabel, QFrame,
    QMessageBox, QListWidget, QListWidgetItem, QFileDialog
)
from PyQt5.QtWebEngineWidgets import QWebEngineView
from PyQt5.QtCore import QUrl, Qt, QSize, QTimer, QMetaObject, Q_ARG
from PyQt5.QtGui import QIcon, QFont

DOWNLOADS_FILE = "downloads.json"
HISTORY_FILE = "history.json"


# =========================
# Downloads Window
# =========================
class DownloadsWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("FireBrowse — Downloads")
        self.setGeometry(350, 250, 700, 450)
        self.download_bars = {}

        # === UI Style ===
        self.setStyleSheet("""
            QMainWindow { background-color: #1e1e1e; }
            QListWidget { background-color: #2b2b2b; border-radius: 8px; color: #fff; }
            QProgressBar {
                background-color: #3c3f41;
                color: white;
                border-radius: 6px;
                text-align: center;
            }
            QProgressBar::chunk {
                background-color: #00c853;
                border-radius: 6px;
            }
            QPushButton {
                background-color: #0078d7;
                color: white;
                border-radius: 6px;
                padding: 6px 12px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #1090ff; }
            QPushButton:pressed { background-color: #005a9e; }
            QLabel {
                color: #cccccc;
                font-size: 15px;
                font-weight: bold;
            }
        """)

        # === Layout ===
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        layout = QVBoxLayout(main_widget)

        title = QLabel("Downloads")
        title.setAlignment(Qt.AlignCenter)
        title.setFont(QFont("Segoe UI", 12, QFont.Bold))
        layout.addWidget(title)

        self.downloads_list = QListWidget()
        layout.addWidget(self.downloads_list)

        self.refresh_btn = QPushButton("Refresh")
        self.refresh_btn.clicked.connect(self.load_downloads)
        layout.addWidget(self.refresh_btn, alignment=Qt.AlignCenter)

        self.load_downloads()
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.load_downloads)
        self.timer.start(2000)  # auto-refresh every 2s

    def load_downloads(self):
        self.downloads_list.clear()
        if not os.path.exists(DOWNLOADS_FILE):
            return
        with open(DOWNLOADS_FILE, "r") as f:
            try:
                data = json.load(f)
            except json.JSONDecodeError:
                data = []

        for d in data:
            item = QListWidgetItem(f"{d['path']} — {d['status']}")
            self.downloads_list.addItem(item)


# =========================
# About Window
# =========================
class AboutWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("About FireBrowse — Development Build")
        self.setFixedSize(440, 540)
        self.current_version = "v10.0-DEV"

        # === Dark Theme ===
        self.setStyleSheet("""
            QMainWindow {
                background-color: #1e1e1e;
            }
            QLabel {
                color: #ffffff;
            }
            QPushButton {
                border-radius: 6px;
                padding: 6px 18px;
                font-weight: bold;
            }
            QPushButton:hover { opacity: 0.9; }
        """)

        # === Layout ===
        main_layout = QVBoxLayout()
        main_layout.setAlignment(Qt.AlignTop)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(10)

        # === Logo ===
        logo = QLabel()
        pixmap = QIcon("icon.png").pixmap(128, 128)
        if not pixmap.isNull():
            logo.setPixmap(pixmap)
        logo.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(logo)

        # === Title ===
        title = QLabel("<span style='font-size:22px; font-weight:bold; color:#ff9800;'>FireBrowse</span>")
        title.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(title)

        version = QLabel(f"<span style='color:#aaaaaa;'>Development Build — {self.current_version}</span>")
        version.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(version)

        # Divider
        divider = QFrame()
        divider.setFrameShape(QFrame.HLine)
        divider.setFrameShadow(QFrame.Sunken)
        divider.setStyleSheet("color: #444; margin-top: 10px; margin-bottom: 10px;")
        main_layout.addWidget(divider)

        # === Info Section ===
        info = QLabel("""
            <p style='color:#cccccc; font-size:13px; line-height:1.4;'>
            © 2025 FireBrowse Contributors. All rights reserved.<br>
            (<a style='color:#64b5f6;' href='https://github.com/myersa1209/FireBrowse'>Project Repository</a>)<br><br>
            FireBrowse is a modern, open-source web browser built in Python using PyQt5.<br><br>
            All product names, logos, and brands are property of their respective owners.
            </p>
        """)
        info.setWordWrap(True)
        info.setAlignment(Qt.AlignTop)
        info.setTextFormat(Qt.RichText)
        info.setOpenExternalLinks(True)
        main_layout.addWidget(info)

        # === Legal Warning ===
        warning = QLabel("""
            <p style='color:#ff5252; font-size:12px; line-height:1.5; text-align:center;'>
            ⚠️ <b>DEVELOPMENT BUILD NOTICE</b><br><br>
            This is a <b>development version</b> of FireBrowse.<br>
            It is <b>not intended for public use</b> and must <b>never</b> be redistributed.<br><br>
            Unauthorized distribution or use by non-approved testers
            may result in <b>legal action</b>.<br><br>
            This software is provided strictly for <b>authorized testers only</b>.
            </p>
        """)
        warning.setAlignment(Qt.AlignCenter)
        warning.setWordWrap(True)
        main_layout.addWidget(warning)

        # === System Info ===
        sys_info = QLabel(f"""
            <p style='color:#888; font-size:12px;'>
            Python {sys.version.split()[0]} • Qt5 GUI<br>
            OS: {sys.platform.title()}
            </p>
        """)
        sys_info.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(sys_info)

        # === Bottom Buttons ===
        bottom_bar = QHBoxLayout()
        bottom_bar.setContentsMargins(0, 15, 0, 0)

        update_btn = QPushButton("✅ Check for Updates")
        update_btn.setStyleSheet("""
            QPushButton {
                background-color: #00c853;
                color: white;
            }
            QPushButton:hover { background-color: #33d17a; }
            QPushButton:pressed { background-color: #009624; }
        """)
        update_btn.clicked.connect(self.check_for_updates)

        close_btn = QPushButton("❌ Close")
        close_btn.setStyleSheet("""
            QPushButton {
                background-color: #d32f2f;
                color: white;
            }
            QPushButton:hover { background-color: #e53935; }
            QPushButton:pressed { background-color: #b71c1c; }
        """)
        close_btn.clicked.connect(self.close)

        bottom_bar.addWidget(update_btn, alignment=Qt.AlignLeft)
        bottom_bar.addStretch(1)
        bottom_bar.addWidget(close_btn, alignment=Qt.AlignRight)
        main_layout.addLayout(bottom_bar)

        container = QWidget()
        container.setLayout(main_layout)
        self.setCentralWidget(container)

    # === Check GitHub for Latest Release ===
    def check_for_updates(self):
        repo_url = "https://api.github.com/repos/myersa1209/FireBrowse/releases/latest"
        try:
            response = requests.get(repo_url, timeout=5)
            if response.status_code == 200:
                data = response.json()
                latest_tag = data.get("tag_name", "")
                if latest_tag and latest_tag != self.current_version:
                    QMessageBox.information(
                        self,
                        "Update Available",
                        f"A new version of FireBrowse is available:\n\n"
                        f"➡️  Latest: {latest_tag}\n"
                        f"🖥️  Current: {self.current_version}\n\n"
                        "Visit the GitHub Releases page to download the update."
                    )
                else:
                    QMessageBox.information(
                        self,
                        "Up to Date",
                        f"You are running the latest version of FireBrowse ({self.current_version})."
                    )
            else:
                QMessageBox.information(
                    self,
                    "Up to Date",
                    f"No releases found. You are running the latest version of FireBrowse ({self.current_version})."
                )
        except Exception as e:
            QMessageBox.warning(
                self,
                "Update Check Failed",
                f"Could not check for updates:\n{e}"
            )


# =========================
# History Window
# =========================
class HistoryWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("FireBrowse — History")
        self.setGeometry(300, 200, 700, 450)

        # === UI Styling ===
        self.setStyleSheet("""
            QMainWindow {
                background-color: #1e1e1e;
            }
            QListWidget {
                background-color: #2b2b2b;
                color: #ffffff;
                border-radius: 8px;
                padding: 8px;
                font-size: 14px;
                selection-background-color: #0078d7;
            }
            QPushButton {
                background-color: #0078d7;
                color: white;
                border-radius: 6px;
                padding: 8px 16px;
                font-weight: bold;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #1090ff;
            }
            QPushButton:pressed {
                background-color: #005a9e;
            }
            QPushButton:disabled {
                background-color: #3c3f41;
                color: #777777;
            }
            QLabel {
                color: #cccccc;
                font-size: 15px;
                font-weight: bold;
                padding-bottom: 4px;
            }
        """)

        # === Main widget ===
        self.main_widget = QWidget()
        self.setCentralWidget(self.main_widget)
        layout = QVBoxLayout()
        self.main_widget.setLayout(layout)

        # === Title label ===
        title = QLabel("Browsing History")
        title.setAlignment(Qt.AlignCenter)
        title.setFont(QFont("Segoe UI", 12, QFont.Bold))
        layout.addWidget(title)

        # === History list ===
        self.history_list = QListWidget()
        layout.addWidget(self.history_list)

        # === Buttons layout ===
        button_layout = QHBoxLayout()
        layout.addLayout(button_layout)

        self.clear_btn = QPushButton("Clear")
        self.clear_btn.clicked.connect(self.clear_history)

        self.export_btn = QPushButton("Export")
        self.export_btn.clicked.connect(self.export_history)

        self.sync_btn = QPushButton("Sync (Beta)")
        self.sync_btn.setEnabled(False)

        button_layout.addStretch(1)
        button_layout.addWidget(self.clear_btn)
        button_layout.addWidget(self.export_btn)
        button_layout.addWidget(self.sync_btn)
        button_layout.addStretch(1)

        # === Load history ===
        self.load_history()

    def load_history(self):
        """Load items from history.json"""
        self.history_list.clear()
        if not os.path.exists(HISTORY_FILE):
            with open(HISTORY_FILE, "w") as f:
                json.dump([], f)

        try:
            with open(HISTORY_FILE, "r") as f:
                history = json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            history = []

        if history:
            for entry in history:
                self.history_list.addItem(entry)
        else:
            self.history_list.addItem("No browsing history found.")

    def clear_history(self):
        """Warn user, clear history and downloads, then restart FireBrowse"""
        confirm = QMessageBox.warning(
            self,
            "Clear History & Downloads",
            "You must restart FireBrowse to continue.\n\n"
            "This will clear both your browsing history and all download logs.\n"
            "Do you want to proceed?",
            QMessageBox.Yes | QMessageBox.No
        )

        if confirm == QMessageBox.Yes:
            # Clear history.json
            with open(HISTORY_FILE, "w") as f:
                json.dump([], f)

            # Clear downloads.json
            if os.path.exists(DOWNLOADS_FILE):
                with open(DOWNLOADS_FILE, "w") as f:
                    json.dump([], f)

            # Restart FireBrowse
            QApplication.quit()
            try:
                subprocess.Popen([sys.executable, sys.argv[0]])
            except Exception:
                # fallback for some exe packing cases
                subprocess.Popen([sys.executable])

    def export_history(self):
        """Export history.json"""
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Export History", "history.json", "JSON Files (*.json)"
        )
        if file_path:
            with open(HISTORY_FILE, "r") as f:
                data = json.load(f)
            with open(file_path, "w") as f:
                json.dump(data, f, indent=4)
            QMessageBox.information(self, "Export Complete", f"History exported to {file_path}")

    @staticmethod
    def add_entry(url: str):
        """Add entry to history.json"""
        if not url:
            return

        if not os.path.exists(HISTORY_FILE):
            with open(HISTORY_FILE, "w") as f:
                json.dump([], f)

        try:
            with open(HISTORY_FILE, "r") as f:
                history = json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            history = []

        history.append(url)
        with open(HISTORY_FILE, "w") as f:
            json.dump(history, f, indent=4)


# =========================
# Module Installer Window
# =========================
class InstallerWindow(QMainWindow):
    REQUIRED = ["PyQt5", "PyQtWebEngine", "requests"]

    def __init__(self):
        super().__init__()
        self.setWindowTitle("FireBrowse Module Installer")
        self.setGeometry(500, 300, 500, 320)

        # === Dark UI Style ===
        self.setStyleSheet("""
            QMainWindow { background-color: #1e1e1e; }
            QLabel { color: #ffffff; font-size: 14px; }
            QPushButton {
                background-color: #0078d7;
                color: white;
                border-radius: 8px;
                padding: 8px 16px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #1090ff; }
            QPushButton:pressed { background-color: #005a9e; }
            QProgressBar {
                background-color: #2b2b2b;
                border-radius: 8px;
                height: 18px;
                color: white;
                text-align: center;
            }
            QProgressBar::chunk {
                background-color: #00c853;
                border-radius: 8px;
            }
        """)

        # === Layout ===
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignTop)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        self.label_title = QLabel("<h2 style='color:#ff9800;'>🔥 FireBrowse Module Installer</h2>")
        self.label_title.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.label_title)

        self.status_label = QLabel("Click 'Install Modules' to begin.")
        self.status_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.status_label)

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, len(self.REQUIRED))
        self.progress_bar.setValue(0)
        layout.addWidget(self.progress_bar)

        self.install_button = QPushButton("🚀 Install Modules")
        self.install_button.clicked.connect(self.start_install)
        layout.addWidget(self.install_button, alignment=Qt.AlignCenter)

        self.exit_button = QPushButton("❌ Close")
        self.exit_button.clicked.connect(self.close)
        layout.addWidget(self.exit_button, alignment=Qt.AlignCenter)
        self.exit_button.setEnabled(False)

        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)

    # === Install modules in thread ===
    def start_install(self):
        self.install_button.setEnabled(False)
        self.exit_button.setEnabled(False)
        self.status_label.setText("Installing required modules...")
        threading.Thread(target=self.install_modules, daemon=True).start()

    def install_modules(self):
        success_count = 0
        for index, pkg in enumerate(self.REQUIRED, start=1):
            self.safe_update_status(f"📦 Installing {pkg}...")
            result = self.install_package(pkg)
            if result:
                success_count += 1
                self.safe_update_status(f"✅ Installed: {pkg}")
            else:
                self.safe_update_status(f"❌ Failed: {pkg}")

            self.safe_progress(index)
            QTimer.singleShot(100, lambda: None)

        if success_count == len(self.REQUIRED):
            self.safe_update_status("✅ All modules installed successfully.")
        else:
            self.safe_update_status("⚠️ Some modules failed to install.")

        QTimer.singleShot(500, self.finish_install)

    @staticmethod
    def install_package(package):
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "--upgrade", package])
            return True
        except Exception as e:
            print(f"Error installing {package}: {e}")
            return False

    # === Safe UI updates ===
    def safe_update_status(self, text):
        QMetaObject.invokeMethod(
            self.status_label, "setText", Qt.QueuedConnection, Q_ARG(str, text)
        )

    def safe_progress(self, value):
        QMetaObject.invokeMethod(
            self.progress_bar, "setValue", Qt.QueuedConnection, Q_ARG(int, value)
        )

    def finish_install(self):
        self.install_button.setEnabled(False)
        self.exit_button.setEnabled(True)
        QMessageBox.information(
            self,
            "Installation Complete",
            "All modules have been installed.\n\nYou're ready to run FireBrowse!"
        )


# =========================
# Main Browser Window
# =========================
class FireBrowse(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("FireBrowse")
        self.setGeometry(150, 150, 1280, 820)
        self.active_downloads = {}

        # === Dark UI Style ===
        self.setStyleSheet("""
            QMainWindow { background-color: #1e1e1e; }
            QToolBar {
                background-color: #2b2b2b;
                padding: 6px;
                border: none;
                spacing: 6px;
            }
            QLineEdit {
                background-color: #3c3f41;
                color: #ffffff;
                border-radius: 6px;
                padding: 6px;
                font-size: 15px;
            }
            QPushButton {
                background-color: #0078d7;
                color: white;
                border-radius: 6px;
                padding: 6px 12px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #1090ff; }
            QPushButton:pressed { background-color: #005a9e; }
            QProgressBar {
                background-color: #2b2b2b;
                color: white;
                border-radius: 6px;
                text-align: center;
                height: 10px;
            }
            QProgressBar::chunk {
                background-color: #00c853;
                border-radius: 6px;
            }
            QLabel { color: #cccccc; }
            QTabWidget::pane { border: 0; }
            QTabBar::tab {
                background-color: #2b2b2b;
                color: #ccc;
                padding: 6px 14px;
                border-top-left-radius: 6px;
                border-top-right-radius: 6px;
                margin: 1px;
            }
            QTabBar::tab:selected {
                background-color: #3c3f41;
                color: white;
                font-weight: bold;
            }
            QTabBar::tab:hover {
                background-color: #404040;
                color: white;
            }
        """)

        # === Tabs ===
        self.tabs = QTabWidget()
        self.tabs.setTabsClosable(True)
        self.tabs.setDocumentMode(True)
        self.tabs.tabCloseRequested.connect(self.close_tab)
        self.tabs.currentChanged.connect(self.update_url_bar)
        self.tabs.setMovable(True)

        # === Toolbar ===
        self.toolbar = QToolBar()
        self.toolbar.setIconSize(QSize(20, 20))
        self.toolbar.setMovable(False)
        self.addToolBar(Qt.TopToolBarArea, self.toolbar)
        self.add_toolbar_buttons()

        # === Downloads Bar ===
        self.download_bar = QFrame()
        self.download_bar.setStyleSheet("background-color: #2b2b2b; border-top: 1px solid #3c3f41;")
        self.download_layout = QHBoxLayout()
        self.download_layout.setContentsMargins(10, 5, 10, 5)
        self.download_bar.setLayout(self.download_layout)
        self.download_bar.setVisible(False)

        # === Main Layout ===
        main_layout = QVBoxLayout()
        main_layout.addWidget(self.tabs)
        main_layout.addWidget(self.download_bar)
        container = QWidget()
        container.setLayout(main_layout)
        self.setCentralWidget(container)

        # Load homepage
        self.load_homepage()

    # === Toolbar with Emojis ===
    def add_toolbar_buttons(self):
        buttons = [
            ("⬅️", "Back", lambda: self.current_browser().back() if self.current_browser() else None),
            ("➡️", "Forward", lambda: self.current_browser().forward() if self.current_browser() else None),
            ("🔄", "Refresh", lambda: self.current_browser().reload() if self.current_browser() else None),
            ("🏠", "Home", self.load_homepage),
            ("🕓", "History", self.open_history),
            ("📥", "Downloads", self.open_downloads),
            ("⚙️", "Run", self.run_action),
            ("➕", "New Tab", lambda: self.add_new_tab(QUrl("https://www.google.com"), "New Tab")),
            ("ℹ️", "About", self.open_about)
        ]

        for emoji, tooltip, action in buttons:
            btn = QAction(emoji, self)
            btn.setToolTip(tooltip)
            btn.triggered.connect(action)
            self.toolbar.addAction(btn)

        # URL bar
        url_layout = QHBoxLayout()
        self.url_bar = QLineEdit()
        self.url_bar.setPlaceholderText("Enter URL or search...")
        self.url_bar.returnPressed.connect(self.navigate_to_url)
        go_button = QPushButton("Go")
        go_button.clicked.connect(self.navigate_to_url)
        url_layout.addWidget(self.url_bar)
        url_layout.addWidget(go_button)
        url_container = QWidget()
        url_container.setLayout(url_layout)
        self.toolbar.addWidget(url_container)

    # === Tabs ===
    def add_new_tab(self, qurl=None, label="New Tab"):
        if qurl is None:
            qurl = QUrl("https://www.google.com")
        browser = QWebEngineView()
        browser.setUrl(qurl)
        browser.page().profile().downloadRequested.connect(self.handle_download)
        browser.urlChanged.connect(self.on_url_changed)
        browser.titleChanged.connect(lambda title: self.tabs.setTabText(self.tabs.indexOf(browser), title[:20]))
        self.tabs.addTab(browser, label)
        self.tabs.setCurrentWidget(browser)

    def on_url_changed(self, url: QUrl):
        self.update_url_bar()
        HistoryWindow.add_entry(url.toString())

    def close_tab(self, index):
        if self.tabs.count() > 1:
            self.tabs.removeTab(index)
        else:
            self.close()

    def current_browser(self):
        return self.tabs.currentWidget()

    # === Smart Navigation (DuckDuckGo + URL) ===
    def navigate_to_url(self):
        text = self.url_bar.text().strip()
        if not text:
            return

        if text.startswith(("http://", "https://")) or ("." in text and " " not in text):
            if not text.startswith(("http://", "https://")):
                text = "https://" + text
            url = QUrl(text)
        else:
            query = QUrl.toPercentEncoding(text)
            url = QUrl(f"https://duckduckgo.com/?q={str(query, 'utf-8')}")
        if self.current_browser():
            self.current_browser().setUrl(url)

    def update_url_bar(self):
        browser = self.current_browser()
        if browser:
            self.url_bar.setText(browser.url().toString())

    # === Homepage ===
    def load_homepage(self):
        local_index = os.path.join(os.getcwd(), "index.html")
        if os.path.exists(local_index):
            self.add_new_tab(QUrl.fromLocalFile(local_index), "Home")
        else:
            self.add_new_tab(QUrl("https://www.google.com"), "Home")

    # === Toolbar Button Actions ===
    def run_action(self):
        QMessageBox.information(self, "Run", "This button is reserved for future actions.")

    def open_history(self):
        self.history_window = HistoryWindow()
        self.history_window.show()

    def open_downloads(self):
        self.downloads_window = DownloadsWindow()
        self.downloads_window.show()

    def open_about(self):
        try:
            self.about_window = AboutWindow()
            self.about_window.show()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Could not open About window:\n{e}")

    # === Downloads ===
    def handle_download(self, download):
        self.download_bar.setVisible(True)
        path = download.path()
        url = download.url().toString()
        name = os.path.basename(path)
        start_time = time.time()

        label = QLabel(name)
        progress = QProgressBar()
        progress.setValue(0)
        info_label = QLabel("Starting...")

        item_layout = QVBoxLayout()
        item_layout.addWidget(label)
        item_layout.addWidget(progress)
        item_layout.addWidget(info_label)

        item_frame = QFrame()
        item_frame.setLayout(item_layout)
        item_frame.setStyleSheet("background-color: #2b2b2b; border: none; margin-right: 20px;")
        self.download_layout.addWidget(item_frame)
        self.active_downloads[url] = (progress, info_label, item_frame)

        if not os.path.exists(DOWNLOADS_FILE):
            with open(DOWNLOADS_FILE, "w") as f:
                json.dump([], f)
        with open(DOWNLOADS_FILE, "r") as f:
            try:
                data = json.load(f)
            except json.JSONDecodeError:
                data = []
        data.append({"url": url, "path": path, "status": "In Progress"})
        with open(DOWNLOADS_FILE, "w") as f:
            json.dump(data, f, indent=4)

        download.downloadProgress.connect(lambda rec, total: self.update_download_progress(url, rec, total, start_time))
        download.finished.connect(lambda: self.download_finished(url))
        download.accept()

    def update_download_progress(self, url, received, total, start_time):
        if total == 0 or url not in self.active_downloads:
            return
        progress, info_label, _ = self.active_downloads[url]
        percent = int(received / total * 100)
        progress.setValue(percent)
        elapsed = time.time() - start_time
        speed = received / max(1, elapsed)
        eta = (total - received) / speed if speed > 0 else 0
        info_label.setText(f"{speed/1024:.1f} KB/s • {eta:.1f}s remaining")

    def download_finished(self, url):
        if url not in self.active_downloads:
            return
        progress, info_label, frame = self.active_downloads[url]
        progress.setValue(100)
        info_label.setText("Completed ✓")

        open_button = QPushButton("Open")
        open_button.setStyleSheet("""
            QPushButton {
                background-color: #00c853;
                color: white;
                border-radius: 6px;
                padding: 4px 10px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #33d17a; }
            QPushButton:pressed { background-color: #009624; }
        """)

        with open(DOWNLOADS_FILE, "r") as f:
            data = json.load(f)
        path = None
        for d in data:
            if d["url"] == url:
                d["status"] = "Completed"
                path = d["path"]
        with open(DOWNLOADS_FILE, "w") as f:
            json.dump(data, f, indent=4)

        if path:
            open_button.clicked.connect(lambda: self.confirm_open_file(path, os.path.basename(path)))
        frame.layout().addWidget(open_button)

        QTimer.singleShot(15000, lambda: frame.setParent(None))
        QTimer.singleShot(16000, self.hide_download_bar_if_empty)

    def confirm_open_file(self, path, filename):
        confirm = QMessageBox.warning(
            self,
            "Security Warning",
            f'"{filename}" may be dangerous.\n\n'
            "While using other sources from the internet can be useful, it can put your computer at risk.\n\n"
            "Only trust programs from a verified publisher, or at the very minimum if you know what you're doing.\n\n"
            f"Location:\n{path}\n\nDo you want to open this file?",
            QMessageBox.Yes | QMessageBox.No
        )
        if confirm == QMessageBox.Yes:
            try:
                if sys.platform.startswith("win"):
                    os.startfile(path)
                elif sys.platform == "darwin":
                    subprocess.Popen(["open", path])
                else:
                    subprocess.Popen(["xdg-open", path])
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Could not open file:\n{e}")

    def hide_download_bar_if_empty(self):
        if self.download_layout.count() == 0:
            self.download_bar.setVisible(False)


# =========================
# Entry Point
# =========================
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = FireBrowse()
    window.show()
    sys.exit(app.exec_())
