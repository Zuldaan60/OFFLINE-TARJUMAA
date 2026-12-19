import sys
from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QTextEdit, QPushButton, QComboBox, QMessageBox, QDialog, QDialogButtonBox,
    QCheckBox, QProgressDialog
)
from .hardware import detect_hardware, choose_profile
from .model_manager import model_ready, install_model
from .engine import TranslationEngine, LANGUAGES

class SetupWorker(QThread):
    status = Signal(str)
    done = Signal()
    failed = Signal(str)
    def __init__(self, model_key, parent=None):
        super().__init__(parent)
        self.model_key = model_key
    def run(self):
        try:
            install_model(self.model_key, lambda message: self.status.emit(message))
            self.done.emit()
        except Exception as error:
            self.failed.emit(str(error))

class TranslationWorker(QThread):
    done = Signal(str)
    failed = Signal(str)
    def __init__(self, engine, text, source, target, parent=None):
        super().__init__(parent)
        self.engine, self.text = engine, text
        self.source, self.target = source, target
    def run(self):
        try:
            self.done.emit(self.engine.translate(self.text, self.source, self.target))
        except Exception as error:
            self.failed.emit(str(error))

class FirstRunDialog(QDialog):
    def __init__(self, hardware, profile, parent=None):
        super().__init__(parent)
        self.profile = profile
        self.setWindowTitle("Dejinta koowaad")
        self.setMinimumWidth(570)
        layout = QVBoxLayout(self)
        title = QLabel("Ku soo dhowow OFFLINE TARJUMAA")
        title.setObjectName("heading")
        layout.addWidget(title)
        layout.addWidget(QLabel("Barnaamijku wuxuu baaray kombiyuutarkaaga. Xaqiiji xogtan:"))
        details = (
            f"Nidaamka: {hardware.os_name} ({hardware.architecture})\n"
            f"Processor: {hardware.cpu_name}\n"
            f"CPU cores: {hardware.physical_cores} physical, {hardware.logical_cores} logical\n"
            f"RAM: {hardware.ram_total_gb} GB guud, {hardware.ram_available_gb} GB bannaan\n"
            f"GPU: {hardware.gpu_name}\n"
            f"Disk: {hardware.disk_free_gb} GB bannaan"
        )
        device = QLabel(details)
        device.setObjectName("deviceBox")
        device.setTextInteractionFlags(Qt.TextSelectableByMouse)
        layout.addWidget(device)
        model = QLabel(
            f"Doorashada otomaatiga ah: {profile['name']}\n"
            f"Model ID: {profile.get('model_id') or 'Lama helin'}\n"
            f"{profile['reason']}\nLuqadaha: English, Soomaali iyo Carabi."
        )
        model.setObjectName("deviceBox")
        layout.addWidget(model)
        self.license_check = QCheckBox(
            "Waan fahmay in model-ka bilowga ahi leeyahay rukhsad CC-BY-NC 4.0, "
            "oo aan ganacsi loogu adeegsan karin rukhsaddan hoosteeda."
        )
        layout.addWidget(self.license_check)
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.button(QDialogButtonBox.Ok).setText("Sii wad")
        buttons.button(QDialogButtonBox.Cancel).setText("Ka bax")
        buttons.accepted.connect(self.accept_checked)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def accept_checked(self):
        if not self.license_check.isChecked():
            QMessageBox.warning(self, "Rukhsadda", "Fadlan xaqiiji inaad fahantay shuruudda rukhsadda.")
            return
        if self.profile["status"] != "available":
            QMessageBox.warning(self, "Qalab aan ku filnayn", self.profile["reason"])
            return
        super().accept()

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("OFFLINE TARJUMAA")
        self.resize(1100, 750)
        self.hardware = detect_hardware()
        self.profile = choose_profile(self.hardware)
        self.engine = None
        self.worker = None
        self.translation_worker = None
        self.build_ui()
        if self.profile["status"] != "available":
            QMessageBox.warning(self, "Qalab u baahan diyaarinta", self.profile["reason"])
        elif model_ready(self.profile["model_key"]):
            self.load_engine()
        else:
            self.first_run()

    def build_ui(self):
        self.setStyleSheet("""
        QMainWindow,QWidget {background:#101a17;color:#edf5ef;font-family:'Segoe UI';}
        QLabel#muted {color:#a5b9ad;}
        QLabel#heading {font-size:22px;font-weight:700;color:#f4fff7;padding:5px;}
        QLabel#deviceBox {background:#1c2b23;border:1px solid #365342;border-radius:10px;padding:12px;}
        QTextEdit {background:#14221b;color:#f4faf6;border:1px solid #344b3e;border-radius:10px;padding:12px;font-size:15px;}
        QComboBox {background:#20352a;color:white;border:1px solid #3c5c49;border-radius:8px;padding:9px;min-width:130px;}
        QPushButton {background:#16875b;color:white;border:0;border-radius:9px;padding:12px 20px;font-weight:600;}
        QPushButton:hover {background:#1b9c69;}
        QPushButton:disabled {background:#405349;color:#b8c7be;}
        """)
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setContentsMargins(28,24,28,24)
        layout.setSpacing(15)
        top = QHBoxLayout()
        brand = QVBoxLayout()
        title = QLabel("OFFLINE TARJUMAA")
        title.setFont(QFont("Segoe UI", 21, QFont.Bold))
        subtitle = QLabel("Tarjumaad maxalli ah. Qoraalkaagu kombiyuutarka ayuu ku sii jiraa.")
        subtitle.setObjectName("muted")
        brand.addWidget(title)
        brand.addWidget(subtitle)
        top.addLayout(brand)
        top.addStretch()
        self.status = QLabel("● Hubinta model-ka...")
        self.status.setStyleSheet("background:#203b2d;color:#9de0b7;padding:9px 13px;border-radius:10px;")
        top.addWidget(self.status)
        layout.addLayout(top)

        controls = QHBoxLayout()
        self.source = QComboBox()
        self.target = QComboBox()
        for label, code in LANGUAGES.items():
            self.source.addItem(label, code)
            self.target.addItem(label, code)
        self.source.setCurrentIndex(0)
        self.target.setCurrentIndex(1)
        controls.addWidget(QLabel("KA SOO TARJUN"))
        controls.addWidget(self.source)
        swap = QPushButton("⇄")
        swap.setFixedWidth(52)
        swap.clicked.connect(self.swap_languages)
        controls.addWidget(swap)
        controls.addWidget(QLabel("U TARJUN"))
        controls.addWidget(self.target)
        controls.addStretch()
        device = QPushButton("Qalabkayga")
        device.setStyleSheet("background:#31443a;")
        device.clicked.connect(self.show_device)
        controls.addWidget(device)
        layout.addLayout(controls)

        panels = QHBoxLayout()
        left = QVBoxLayout()
        left.addWidget(QLabel("QORAALKAAGA"))
        self.input = QTextEdit()
        self.input.setPlaceholderText("Halkan ku qor ama ku dheji qoraalka...")
        left.addWidget(self.input)
        right = QVBoxLayout()
        right.addWidget(QLabel("TARJUMAADDA"))
        self.output = QTextEdit()
        self.output.setReadOnly(True)
        self.output.setPlaceholderText("Tarjumaaddu halkan ayay ka muuqanaysaa...")
        right.addWidget(self.output)
        panels.addLayout(left, 1)
        panels.addLayout(right, 1)
        layout.addLayout(panels, 1)

        actions = QHBoxLayout()
        clear = QPushButton("Nadiifi")
        clear.setStyleSheet("background:#31443a;")
        clear.clicked.connect(self.clear_text)
        copy = QPushButton("Nuqul ka samee")
        copy.setStyleSheet("background:#31443a;")
        copy.clicked.connect(lambda: QApplication.clipboard().setText(self.output.toPlainText()))
        self.translate_button = QPushButton("TARJUN")
        self.translate_button.clicked.connect(self.translate)
        actions.addWidget(clear)
        actions.addWidget(copy)
        actions.addStretch()
        actions.addWidget(self.translate_button)
        layout.addLayout(actions)
        footer = QLabel("Marka model-ka la rakibo, tarjumaaddu internet uma baahna.")
        footer.setObjectName("muted")
        layout.addWidget(footer)

    def first_run(self):
        dialog = FirstRunDialog(self.hardware, self.profile, self)
        if dialog.exec() == QDialog.Accepted:
            self.install_model()

    def install_model(self):
        self.progress = QProgressDialog("Diyaarinta model-ka...", "", 0, 0, self)
        self.progress.setWindowTitle("Rakibidda model-ka")
        self.progress.setWindowModality(Qt.WindowModal)
        self.progress.show()
        self.progress.setCancelButton(None)
        self.worker = SetupWorker(self.profile["model_key"], self)
        self.worker.status.connect(self.progress.setLabelText)
        self.worker.done.connect(self.install_done)
        self.worker.failed.connect(self.install_failed)
        self.worker.start()

    def install_done(self):
        self.progress.close()
        QMessageBox.information(self, "Waa diyaar", "Model-ka waa la rakibay. Hadda waxaad tarjumi kartaa adigoon internet haysan.")
        self.load_engine()

    def install_failed(self, message):
        self.progress.close()
        QMessageBox.critical(self, "Rakibiddu way fashilantay", message)

    def load_engine(self):
        try:
            self.engine = TranslationEngine(self.profile["model_key"], self.profile["threads"])
            self.status.setText("● Matoorka offline-ka waa diyaar")
        except Exception as error:
            self.status.setText("● Model-ka lama diyaarin")
            self.translate_button.setEnabled(False)
            QMessageBox.warning(self, "Matoorka tarjumaadda", str(error))

    def translate(self):
        if self.engine is None:
            QMessageBox.warning(self, "Matoorka", "Marka hore rakib model-ka.")
            return
        text = self.input.toPlainText().strip()
        if not text:
            QMessageBox.information(self, "Qoraal ma jiro", "Fadlan geli qoraalka aad rabto in la tarjumo.")
            return
        source, target = self.source.currentData(), self.target.currentData()
        if source == target:
            self.output.setPlainText(text)
            return
        self.translate_button.setEnabled(False)
        self.translate_button.setText("WAA LA TARJUMAYAA...")
        self.status.setText("● Tarjumaaddu way socotaa")
        self.translation_worker = TranslationWorker(self.engine, text, source, target, self)
        self.translation_worker.done.connect(self.translation_done)
        self.translation_worker.failed.connect(self.translation_failed)
        self.translation_worker.start()

    def translation_done(self, result):
        self.output.setPlainText(result)
        self.translate_button.setEnabled(True)
        self.translate_button.setText("TARJUN")
        self.status.setText("● Matoorka offline-ka waa diyaar")

    def translation_failed(self, message):
        self.translate_button.setEnabled(True)
        self.translate_button.setText("TARJUN")
        self.status.setText("● Khalad tarjumaad")
        QMessageBox.critical(self, "Khalad tarjumaad", message)

    def swap_languages(self):
        first, second = self.source.currentIndex(), self.target.currentIndex()
        self.source.setCurrentIndex(second)
        self.target.setCurrentIndex(first)

    def clear_text(self):
        self.input.clear()
        self.output.clear()

    def show_device(self):
        info = (
            f"Processor: {self.hardware.cpu_name}\n"
            f"RAM: {self.hardware.ram_total_gb} GB guud, {self.hardware.ram_available_gb} GB bannaan\n"
            f"CPU cores: {self.hardware.physical_cores} physical, {self.hardware.logical_cores} logical\n"
            f"GPU: {self.hardware.gpu_name}\n"
            f"Disk bannaan: {self.hardware.disk_free_gb} GB\n\n"
            f"Habka la doortay: {self.profile['name']}\n"
            f"Model: {self.profile.get('model_id')}\n{self.profile['reason']}"
        )
        QMessageBox.information(self, "Xogta kombiyuutarka", info)

def main():
    app = QApplication(sys.argv)
    app.setApplicationName("OFFLINE TARJUMAA")
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
