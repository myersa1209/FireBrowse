#!/usr/bin/env python3
import sys
import os
import subprocess
import threading
import shutil
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QVBoxLayout, QLabel, QPushButton,
    QWidget, QFileDialog, QProgressBar, QTextEdit, QMessageBox, QHBoxLayout
)
from PyQt5.QtCore import Qt, QMetaObject, Q_ARG


class ExeBuilder(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("🔥 Python to EXE Builder")
        self.setGeometry(450, 250, 640, 400)

        # === Dark Theme ===
        self.setStyleSheet("""
            QMainWindow { background-color: #1e1e1e; }
            QLabel { color: #ffffff; font-size: 14px; }
            QPushButton {
                background-color: #0078d7;
                color: white;
                border-radius: 6px;
                padding: 8px 14px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #1090ff; }
            QPushButton:pressed { background-color: #005a9e; }
            QTextEdit {
                background-color: #2b2b2b;
                color: #00ff88;
                border-radius: 6px;
                font-family: Consolas;
                font-size: 12px;
            }
            QProgressBar {
                background-color: #2b2b2b;
                border-radius: 6px;
                text-align: center;
                color: white;
            }
            QProgressBar::chunk {
                background-color: #00c853;
                border-radius: 6px;
            }
        """)

        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignTop)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(10)

        self.label = QLabel("Select a Python (.py) file to convert into an EXE.")
        self.label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.label)

        btn_layout = QHBoxLayout()
        self.select_btn = QPushButton("📂 Select Python File")
        self.select_btn.clicked.connect(self.select_file)
        btn_layout.addWidget(self.select_btn)

        self.icon_btn = QPushButton("🖼️ Add Icon (Optional)")
        self.icon_btn.clicked.connect(self.select_icon)
        btn_layout.addWidget(self.icon_btn)

        layout.addLayout(btn_layout)

        self.build_btn = QPushButton("🚀 Build EXE")
        self.build_btn.setEnabled(False)
        self.build_btn.clicked.connect(self.start_build)
        layout.addWidget(self.build_btn)

        self.progress = QProgressBar()
        self.progress.setRange(0, 0)
        self.progress.setVisible(False)
        layout.addWidget(self.progress)

        self.log = QTextEdit()
        self.log.setReadOnly(True)
        layout.addWidget(self.log)

        self.file_path = None
        self.icon_path = None

        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)

    # === File Selectors ===
    def select_file(self):
        path, _ = QFileDialog.getOpenFileName(self, "Select Python File", "", "Python Files (*.py)")
        if path:
            self.file_path = path
            self.log.append(f"✅ Selected file: {path}")
            self.build_btn.setEnabled(True)

    def select_icon(self):
        path, _ = QFileDialog.getOpenFileName(self, "Select Icon", "", "Icon Files (*.ico)")
        if path:
            self.icon_path = path
            self.log.append(f"🖼️ Icon selected: {path}")

    # === Build Process ===
    def start_build(self):
        if not self.file_path:
            QMessageBox.warning(self, "Error", "No Python file selected!")
            return
        self.progress.setVisible(True)
        self.log.append("\n🚧 Starting build process...")
        threading.Thread(target=self.build_exe, daemon=True).start()

    def build_exe(self):
        try:
            # Ensure PyInstaller exists
            try:
                import PyInstaller
                self.log.append("✅ PyInstaller is installed.")
            except ImportError:
                self.log.append("📦 Installing PyInstaller...")
                subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])

            # Clean old builds
            for folder in ["build", "dist", "__pycache__"]:
                if os.path.exists(folder):
                    shutil.rmtree(folder)
                    self.log.append(f"🧹 Removed old {folder}/")

            # Build command — fixed to use python -m PyInstaller
            icon_flag = f'--icon="{self.icon_path}"' if self.icon_path else ""
            name = os.path.splitext(os.path.basename(self.file_path))[0]
            cmd = [
                sys.executable, "-m", "PyInstaller",
                "--noconsole", "--onefile", "--name", name
            ]
            if self.icon_path:
                cmd.extend(["--icon", self.icon_path])
            cmd.append(self.file_path)

            self.log.append(f"\n▶ Running: {' '.join(cmd)}\n")
            process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)

            for line in iter(process.stdout.readline, ''):
                QMetaObject.invokeMethod(
                    self.log, "append", Qt.QueuedConnection, Q_ARG(str, line.strip())
                )

            process.wait()

            if process.returncode == 0:
                exe_path = os.path.join("dist", f"{name}.exe")
                self.log.append(f"\n✅ Build complete! EXE at: {os.path.abspath(exe_path)}")
                QMessageBox.information(self, "Build Complete", f"EXE created:\n{os.path.abspath(exe_path)}")
            else:
                self.log.append("\n❌ Build failed.")
                QMessageBox.critical(self, "Build Failed", "An error occurred during the build process.")
        except Exception as e:
            self.log.append(f"\n❌ Error: {e}")
            QMessageBox.critical(self, "Error", str(e))
        finally:
            QMetaObject.invokeMethod(self.progress, "setVisible", Qt.QueuedConnection, Q_ARG(bool, False))


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = ExeBuilder()
    window.show()
    sys.exit(app.exec_())
