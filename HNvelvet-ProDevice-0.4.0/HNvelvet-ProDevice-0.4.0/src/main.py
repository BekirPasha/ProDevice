from core import *
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QMenu, QGridLayout

ICONS = APP_DIR / "icons"

class BusinessDevice(ProDevice):
    def stylesheet(self):
        return super().stylesheet() + """
        QMainWindow, QWidget { background: #ffffff; color: #202124; }
        QFrame#sidebar { background: #f5f5f7; border-right: 1px solid #dedee3; }
        QFrame#devicepane { background: #fbfbfc; border-right: 1px solid #dedee3; }
        QFrame#detailpane { background: white; border: 1px solid #e4e4e8; border-radius: 12px; }
        QPushButton#navSelected { background: #e1e2e7; color: #202124; }
        QPushButton#primary { background: #007aff; color: white; }
        QListWidget::item:selected { background: #e4e5e9; color: #202124; }
        """
    def build_ui(self):
        super().build_ui()
        mapping = {"Cihazlar":"minfo", "Aktivite":"mquestionb", "Yetki":"auth",
                   "Cihaz grupları":"minfo", "Telemetri":"malert", "Ayarlar":"mgear", "Bilgi":"minfo"}
        for name, b in self.nav_buttons.items():
            b.setText(name)
            b.setIcon(QIcon(str(ICONS / (mapping[name]+".svg"))))
            b.setIconSize(__import__("PySide6.QtCore",fromlist=["QSize"]).QSize(22,22))
        self.sidebar.findChild(QLabel, "muted").setText("HNvelvet Systems · 0.4.0")
        self.power_btn = QPushButton("Güç seçenekleri")
        self.power_btn.setIcon(QIcon(str(ICONS/"power.svg")))
        self.power_btn.clicked.connect(self.power_menu)
        self.devicepane.layout().addWidget(self.power_btn)
    def make_overview(self):
        page = QWidget()
        lay = QVBoxLayout(page)
        lay.setContentsMargins(30,26,30,26)
        lay.setSpacing(14)
        self.overline = QLabel("CİHAZLAR / GENEL BAKIŞ")
        self.overline.setObjectName("section")
        lay.addWidget(self.overline)
        self.device_name = QLabel("Henüz cihaz seçilmedi")
        self.device_name.setStyleSheet("font-size:30px;font-weight:700;")
        lay.addWidget(self.device_name)
        self.device_serial = QLabel("Bir Android cihaz bağlayın.")
        self.device_serial.setObjectName("muted")
        lay.addWidget(self.device_serial)
        self.connection_badge = QLabel("● Bağlantı bekleniyor")
        lay.addWidget(self.connection_badge)
        lay.addSpacing(8)
        heading = QLabel("Genel bakış")
        heading.setStyleSheet("font-size:19px;font-weight:700;")
        lay.addWidget(heading)
        card = QFrame()
        card.setObjectName("detailpane")
        grid = QGridLayout(card)
        grid.setContentsMargins(20,20,20,20)
        grid.setHorizontalSpacing(24)
        grid.setVerticalSpacing(20)
        self.detail_labels = {}
        for i,key in enumerate(["Üretici","Seri","Model","İşletim sistemi","Android sürümü","Süper Kullanıcı (Root)"]):
            box = QVBoxLayout()
            label = QLabel(key); label.setObjectName("muted")
            value = QLabel("—"); value.setWordWrap(True)
            value.setStyleSheet("font-size:14px;font-weight:600;")
            box.addWidget(label); box.addWidget(value)
            grid.addLayout(box,i//2,i%2)
            self.detail_labels[key] = value
        lay.addWidget(card)
        tele = QFrame(); tele.setObjectName("detailpane")
        tl = QVBoxLayout(tele); tl.setContentsMargins(20,16,20,16)
        title = QLabel("Telemetri"); title.setStyleSheet("font-size:18px;font-weight:700;")
        tl.addWidget(title)
        self.telemetry_state = QLabel("Henüz alınmadı"); self.telemetry_state.setObjectName("muted")
        tl.addWidget(self.telemetry_state)
        self.report_btn = QPushButton("İşlemlere başla  →")
        self.report_btn.setObjectName("primary")
        self.report_btn.clicked.connect(self.export_dialog)
        tl.addWidget(self.report_btn)
        lay.addWidget(tele)
        lay.addStretch()
        return page
    def power_menu(self):
        d = self.selected
        if not d or d.status != "device":
            QMessageBox.information(self,"Cihaz gerekli","Bağlı ve yetkilendirilmiş bir cihaz seçin.")
            return
        menu = QMenu(self)
        actions = [("Yeniden başlat", ["reboot"]),
                   ("Yeniden başlat (Fastboot)", ["reboot","bootloader"]),
                   ("Yeniden başlat (Recovery)", ["reboot","recovery"]),
                   ("Kapat", ["shell","reboot","-p"]),
                   ("Uyku (ekranı kilitle)", ["shell","input","keyevent","223"])]
        for name, args in actions:
            action = menu.addAction(name)
            action.triggered.connect(lambda checked=False,n=name,a=args: self.power_action(n,a))
        menu.exec(self.power_btn.mapToGlobal(self.power_btn.rect().bottomLeft()))
    def power_action(self, name, args):
        d = self.selected
        if not d or d.status != "device": return
        if QMessageBox.question(self,"Güç işlemi",f"{d.model}: {name} işlemi yapılsın mı?\nAçık çalışmalar kaybolabilir.", QMessageBox.Yes|QMessageBox.No,QMessageBox.No) != QMessageBox.Yes: return
        try:
            run_adb(args,d.serial)
            self.state.setdefault("activity",[]).append(f"{datetime.now().isoformat(timespec='seconds')} · {d.model} · {name}")
            write_state(self.state)
        except Exception as e:
            QMessageBox.warning(self,"İşlem başarısız",str(e))

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setApplicationName("HNvelvet ProDevice")
    window = BusinessDevice()
    window.show()
    sys.exit(app.exec())
