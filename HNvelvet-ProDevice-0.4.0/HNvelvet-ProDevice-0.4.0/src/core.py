from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import uuid
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path
from html import escape

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFont, QFontDatabase, QAction
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QListWidget, QListWidgetItem, QFrame, QStackedWidget,
    QMessageBox, QFileDialog, QLineEdit, QPlainTextEdit, QProgressBar,
    QSizePolicy, QSpacerItem
)
from PySide6.QtPrintSupport import QPrinter
from PySide6.QtGui import QTextDocument

APP_DIR = Path(__file__).resolve().parent.parent
STATE_FILE = APP_DIR / "prodevice_state.json"
FONT_DIR = APP_DIR / "fonts"


def load_inter_fonts() -> str:
    loaded = 0
    if FONT_DIR.exists():
        for path in sorted(list(FONT_DIR.glob("*.ttf")) + list(FONT_DIR.glob("*.otf"))):
            if QFontDatabase.addApplicationFont(str(path)) >= 0:
                loaded += 1
    return "Inter" if loaded else "Segoe UI"


def run_adb(args: list[str], serial: str | None = None, timeout: int = 12) -> str:
    adb = shutil.which("adb")
    if not adb:
        local = APP_DIR / "adb.exe"
        if local.exists():
            adb = str(local)
    if not adb:
        raise RuntimeError("ADB bulunamadı. Android Platform Tools'u PATH'e ekleyin veya adb.exe dosyasını uygulama klasörüne koyun.")
    command = [adb]
    if serial:
        command += ["-s", serial]
    command += args
    result = subprocess.run(command, capture_output=True, text=True, timeout=timeout,
                            encoding="utf-8", errors="replace", creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    if result.returncode != 0 and result.stderr.strip():
        raise RuntimeError(result.stderr.strip())
    return result.stdout.strip()


def read_state() -> dict:
    try:
        return json.loads(STATE_FILE.read_text(encoding="utf-8"))
    except Exception:
        return {"known_devices": {}, "activity": []}


def write_state(state: dict) -> None:
    STATE_FILE.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")


@dataclass
class Device:
    serial: str
    status: str
    model: str = "Bilinmiyor"
    manufacturer: str = "Bilinmiyor"
    brand: str = "Bilinmiyor"
    product: str = "Bilinmiyor"
    android: str = "Bilinmiyor"
    build: str = "Bilinmiyor"
    sdk: str = "Bilinmiyor"


class ProDevice(QMainWindow):
    def __init__(self):
        super().__init__()
        self.font_family = load_inter_fonts()
        self.state = read_state()
        self.devices: list[Device] = []
        self.selected: Device | None = None
        self.current_page = "Cihazlar"
        self.setWindowTitle("HNvelvet ProDevice")
        self.resize(1440, 900)
        self.setMinimumSize(1120, 720)
        self.setStyleSheet(self.stylesheet())
        self.build_ui()
        self.refresh_devices()
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.refresh_devices)
        self.timer.start(4000)

    def stylesheet(self):
        return f"""
        * {{ font-family: "{self.font_family}"; }}
        QMainWindow, QWidget {{ background: #f5f6f8; color: #20232a; }}
        QLabel {{ background: transparent; }}
        QFrame#sidebar {{ background: #ffffff; border-right: 1px solid #e8eaf0; }}
        QFrame#devicepane {{ background: #ffffff; border-right: 1px solid #e8eaf0; }}
        QFrame#detailpane {{ background: #ffffff; border: 1px solid #e8eaf0; border-radius: 18px; }}
        QLabel#brand {{ font-size: 21px; font-weight: 750; letter-spacing: -0.6px; }}
        QLabel#muted {{ color: #818895; font-size: 12px; }}
        QLabel#section {{ color: #858c98; font-size: 10px; font-weight: 700; letter-spacing: 1px; }}
        QPushButton {{ border: 0; border-radius: 9px; padding: 10px 12px; background: transparent; text-align: left; color: #4c5360; font-size: 13px; }}
        QPushButton:hover {{ background: #f1f4f9; }}
        QPushButton#navSelected {{ background: #edf4ff; color: #1769d2; font-weight: 650; }}
        QPushButton#primary {{ background: #2678e8; color: white; font-weight: 650; padding: 12px 16px; }}
        QPushButton#primary:hover {{ background: #1768d7; }}
        QPushButton#secondary {{ background: #f1f3f6; color: #333a46; font-weight: 600; }}
        QPushButton#secondary:hover {{ background: #e8ebf0; }}
        QListWidget {{ border: 0; outline: 0; background: transparent; }}
        QListWidget::item {{ padding: 12px 10px; margin: 2px 0; border-radius: 10px; color: #303641; }}
        QListWidget::item:selected {{ background: #edf4ff; color: #1769d2; }}
        QLineEdit {{ background: #f5f6f8; border: 1px solid #eceef2; border-radius: 9px; padding: 10px; }}
        QPlainTextEdit {{ background: #f7f8fa; border: 1px solid #eceef2; border-radius: 10px; padding: 10px; }}
        QProgressBar {{ border: 0; background: #edf0f4; border-radius: 4px; height: 7px; }}
        QProgressBar::chunk {{ background: #2678e8; border-radius: 4px; }}
        """ 

    def build_ui(self):
        central = QWidget()
        outer = QHBoxLayout(central)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        self.sidebar = QFrame()
        self.sidebar.setObjectName("sidebar")
        self.sidebar.setFixedWidth(218)
        sl = QVBoxLayout(self.sidebar)
        sl.setContentsMargins(18, 25, 16, 20)
        sl.setSpacing(7)
        brand = QLabel("HNvelvet")
        brand.setObjectName("brand")
        sl.addWidget(brand)
        sub = QLabel("PRODEVICE")
        sub.setObjectName("section")
        sl.addWidget(sub)
        sl.addSpacing(24)
        self.nav_buttons = {}
        for name, glyph in [
            ("Cihazlar", "▣"), ("Aktivite", "◷"), ("Yetki", "◇"),
            ("Cihaz grupları", "▤"), ("Telemetri", "▥"),
            ("Ayarlar", "⚙"), ("Bilgi", "ⓘ")
        ]:
            b = QPushButton(f"{glyph}    {name}")
            b.setCursor(Qt.PointingHandCursor)
            b.clicked.connect(lambda checked=False, n=name: self.navigate(n))
            sl.addWidget(b)
            self.nav_buttons[name] = b
        sl.addStretch()
        footer = QLabel("HNvelvet Systems  ·  0.3.0")
        footer.setObjectName("muted")
        sl.addWidget(footer)

        self.devicepane = QFrame()
        self.devicepane.setObjectName("devicepane")
        self.devicepane.setFixedWidth(300)
        dl = QVBoxLayout(self.devicepane)
        dl.setContentsMargins(18, 25, 18, 20)
        dl.setSpacing(10)
        title = QLabel("Cihazlar")
        title.setStyleSheet("font-size:18px;font-weight:700;")
        dl.addWidget(title)
        self.search = QLineEdit()
        self.search.setPlaceholderText("Cihaz ara...")
        self.search.textChanged.connect(self.filter_devices)
        dl.addWidget(self.search)
        self.device_status = QLabel("Bağlantılar kontrol ediliyor…")
        self.device_status.setObjectName("muted")
        dl.addWidget(self.device_status)
        self.device_list = QListWidget()
        self.device_list.currentRowChanged.connect(self.select_device)
        dl.addWidget(self.device_list, 1)
        refresh = QPushButton("↻    Yenile")
        refresh.setObjectName("secondary")
        refresh.clicked.connect(self.refresh_devices)
        dl.addWidget(refresh)

        self.stack = QStackedWidget()
        self.overview = self.make_overview()
        self.other_page = self.make_other_page()
        self.stack.addWidget(self.overview)
        self.stack.addWidget(self.other_page)

        outer.addWidget(self.sidebar)
        outer.addWidget(self.devicepane)
        outer.addWidget(self.stack, 1)
        self.setCentralWidget(central)
        self.navigate("Cihazlar")

    def make_overview(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(30, 28, 30, 28)
        layout.setSpacing(18)
        top = QHBoxLayout()
        self.overline = QLabel("CİHAZ ÜST BAKIŞI")
        self.overline.setObjectName("section")
        top.addWidget(self.overline)
        top.addStretch()
        self.connection_badge = QLabel("● Bağlantı bekleniyor")
        self.connection_badge.setStyleSheet("color:#8a919d;font-size:12px;font-weight:600;")
        top.addWidget(self.connection_badge)
        layout.addLayout(top)

        self.device_name = QLabel("Henüz cihaz seçilmedi")
        self.device_name.setStyleSheet("font-size:30px;font-weight:750;letter-spacing:-1px;")
        layout.addWidget(self.device_name)
        self.device_serial = QLabel("Bir Android cihaz bağlayın veya listeden cihaz seçin.")
        self.device_serial.setObjectName("muted")
        layout.addWidget(self.device_serial)

        card = QFrame()
        card.setObjectName("detailpane")
        cl = QVBoxLayout(card)
        cl.setContentsMargins(22, 20, 22, 20)
        cl.setSpacing(13)
        h = QLabel("Detaylar")
        h.setStyleSheet("font-size:16px;font-weight:700;")
        cl.addWidget(h)
        self.detail_labels = {}
        for key in ["Üretici", "Seri", "Model", "İşletim sistemi", "Android sürümü", "Süper Kullanıcı (Root)"]:
            row = QHBoxLayout()
            k = QLabel(key)
            k.setObjectName("muted")
            v = QLabel("—")
            v.setStyleSheet("font-weight:600;")
            row.addWidget(k)
            row.addStretch()
            row.addWidget(v)
            cl.addLayout(row)
            self.detail_labels[key] = v
        layout.addWidget(card)

        tele = QFrame()
        tele.setObjectName("detailpane")
        tl = QVBoxLayout(tele)
        tl.setContentsMargins(22, 18, 22, 18)
        row = QHBoxLayout()
        t = QLabel("Telemetri")
        t.setStyleSheet("font-size:16px;font-weight:700;")
        row.addWidget(t)
        row.addStretch()
        self.telemetry_state = QLabel("Henüz alınmadı")
        self.telemetry_state.setStyleSheet("color:#7b8491;font-size:12px;")
        row.addWidget(self.telemetry_state)
        tl.addLayout(row)
        desc = QLabel("Cihazın teknik bilgilerini ve uygulama envanterini inceleyin. Raporlar yalnızca bu bilgisayara kaydedilir.")
        desc.setObjectName("muted")
        desc.setWordWrap(True)
        tl.addWidget(desc)
        btnrow = QHBoxLayout()
        btnrow.addStretch()
        self.report_btn = QPushButton("İşlemlere başla  →")
        self.report_btn.setObjectName("primary")
        self.report_btn.clicked.connect(self.export_dialog)
        btnrow.addWidget(self.report_btn)
        tl.addLayout(btnrow)
        layout.addWidget(tele)
        layout.addStretch()
        return page

    def make_other_page(self):
        page = QWidget()
        lay = QVBoxLayout(page)
        lay.setContentsMargins(32, 30, 32, 30)
        self.other_title = QLabel("Aktivite")
        self.other_title.setStyleSheet("font-size:28px;font-weight:750;")
        lay.addWidget(self.other_title)
        self.other_desc = QLabel("ProDevice işlemleriniz burada görüntülenir.")
        self.other_desc.setObjectName("muted")
        lay.addWidget(self.other_desc)
        self.other_text = QPlainTextEdit()
        self.other_text.setReadOnly(True)
        lay.addWidget(self.other_text, 1)
        return page

    def navigate(self, name):
        self.current_page = name
        for n, b in self.nav_buttons.items():
            b.setObjectName("navSelected" if n == name else "")
            b.style().unpolish(b); b.style().polish(b)
        if name == "Cihazlar":
            self.stack.setCurrentWidget(self.overview)
        else:
            self.stack.setCurrentWidget(self.other_page)
            self.other_title.setText(name)
            descriptions = {
                "Aktivite": "Bu oturumdaki cihaz bağlantıları ve rapor işlemleri.",
                "Yetki": "ADB bağlantı durumu ve cihazda verdiğiniz USB hata ayıklama onayları.",
                "Cihaz grupları": "Cihaz grupları bu prototipte yerel olarak planlanmıştır.",
                "Telemetri": "Teknik cihaz raporları oluşturun ve dışa aktarın. Veriler sunucuya gönderilmez.",
                "Ayarlar": "Yerel uygulama ayarları.",
                "Bilgi": "HNvelvet ProDevice 0.3.0 · Android cihaz yönetim prototipi."
            }
            self.other_desc.setText(descriptions.get(name, ""))
            if name == "Aktivite":
                entries = self.state.get("activity", [])
                self.other_text.setPlainText("\n".join(entries[-100:]) or "Henüz aktivite yok.")
            elif name == "Yetki":
                self.other_text.setPlainText("ADB yetkisi, Android cihazındaki USB hata ayıklama penceresinden verilir.\nBu uygulama yetkiyi gizlice vermez veya aşmaz.\n\nBağlı cihaz durumu: " + (self.selected.status if self.selected else "Cihaz seçilmedi"))
            elif name == "Telemetri":
                self.other_text.setPlainText("Rapor kapsamı:\n• Cihaz ve yapı özellikleri\n• Donanım özeti\n• Kurulu paket adları ve erişilebilen sürüm bilgileri\n• Oluşturulma tarihi, rapor numarası ve cihaz modeli\n\nE-posta içerikleri, mesajlar, kişiler, parolalar, oturum belirteçleri veya özel uygulama verileri alınmaz.\nRaporlar yalnızca sizin seçtiğiniz yerel dosyaya kaydedilir.")
            else:
                self.other_text.setPlainText("Bu alan sonraki sürümlerde genişletilecek.")

    def refresh_devices(self):
        try:
            raw = run_adb(["devices"])
        except Exception as e:
            self.device_status.setText("ADB kullanılamıyor")
            self.device_list.clear()
            self.devices = []
            self.show_no_device(str(e))
            return
        found = []
        for line in raw.splitlines()[1:]:
            bits = line.strip().split()
            if len(bits) >= 2 and bits[1] in ("device", "offline", "unauthorized"):
                serial, status = bits[0], bits[1]
                try:
                    props = run_adb(["shell", "getprop"], serial) if status == "device" else ""
                    p = {}
                    for ln in props.splitlines():
                        m = re.match(r"\[([^\]]+)\]: \[(.*)\]", ln)
                        if m: p[m.group(1)] = m.group(2)
                    d = Device(
                        serial, status,
                        p.get("ro.product.model", "Bilinmiyor"),
                        p.get("ro.product.manufacturer", "Bilinmiyor"),
                        p.get("ro.product.brand", "Bilinmiyor"),
                        p.get("ro.product.name", "Bilinmiyor"),
                        p.get("ro.build.version.release", "Bilinmiyor"),
                        p.get("ro.build.display.id", "Bilinmiyor"),
                        p.get("ro.build.version.sdk", "Bilinmiyor")
                    )
                except Exception:
                    d = Device(serial, status)
                found.append(d)
                self.state.setdefault("known_devices", {})[serial] = {"model": d.model, "manufacturer": d.manufacturer, "brand": d.brand}
        known = self.state.setdefault("known_devices", {})
        live_serials = {d.serial for d in found}
        for serial, info in known.items():
            if serial not in live_serials:
                found.append(Device(serial, "disconnected", info.get("model", "Bilinmiyor"),
                                    info.get("manufacturer", "Bilinmiyor"), info.get("brand", "Bilinmiyor")))
        self.devices = sorted(found, key=lambda d: (0 if d.status == "device" else 1, d.model.lower()))
        self.state["known_devices"] = known
        write_state(self.state)
        active = sum(1 for d in self.devices if d.status == "device")
        self.device_status.setText(f"{active} aktif · {len(self.devices)-active} bağlı değil")
        self.populate_device_list()
        if self.selected:
            match = next((d for d in self.devices if d.serial == self.selected.serial), None)
            if match:
                self.selected = match
                self.update_details(match)
        elif self.devices:
            self.device_list.setCurrentRow(0)
        else:
            self.show_no_device("Cihaz bulunamadı. USB hata ayıklamayı açıp cihazdaki izin penceresini onaylayın.")

    def populate_device_list(self):
        current_serial = self.selected.serial if self.selected else None
        self.device_list.blockSignals(True)
        self.device_list.clear()
        for d in self.devices:
            active = d.status == "device"
            label = f"●  {d.model}\n    {d.serial}" if active else f"○  {d.model}\n    {d.serial}"
            item = QListWidgetItem(label)
            item.setData(Qt.UserRole, d.serial)
            item.setForeground(Qt.darkGreen if active else Qt.gray)
            self.device_list.addItem(item)
            if d.serial == current_serial:
                self.device_list.setCurrentItem(item)
        self.device_list.blockSignals(False)
        if self.device_list.currentRow() < 0 and self.devices:
            self.device_list.setCurrentRow(0)

    def filter_devices(self, text):
        for i in range(self.device_list.count()):
            item = self.device_list.item(i)
            item.setHidden(text.lower() not in item.text().lower())

    def select_device(self, row):
        if row < 0 or row >= self.device_list.count():
            return
        serial = self.device_list.item(row).data(Qt.UserRole)
        self.selected = next((d for d in self.devices if d.serial == serial), None)
        if self.selected:
            self.update_details(self.selected)

    def update_details(self, d):
        self.device_name.setText(d.model)
        self.device_serial.setText(f"{d.serial}  ·  {d.model}")
        active = d.status == "device"
        self.connection_badge.setText("● Bağlı" if active else ("● Yetki bekleniyor" if d.status == "unauthorized" else "● Bağlı değil"))
        self.connection_badge.setStyleSheet(f"color:{'#16834b' if active else '#9a7b35' if d.status == 'unauthorized' else '#8a919d'};font-size:12px;font-weight:650;")
        vals = {
            "Üretici": d.manufacturer, "Seri": d.brand, "Model": d.model,
            "İşletim sistemi": d.build if d.build != "Bilinmiyor" else "Bilinmiyor",
            "Android sürümü": d.android, "Süper Kullanıcı (Root)": "Kontrol edilmedi"
        }
        for k, v in vals.items():
            self.detail_labels[k].setText(v)
        self.report_btn.setEnabled(active)

    def show_no_device(self, message):
        self.selected = None
        self.device_name.setText("Cihaz bulunamadı")
        self.device_serial.setText(message)
        self.connection_badge.setText("● Bağlı değil")
        for v in self.detail_labels.values(): v.setText("—")
        self.report_btn.setEnabled(False)

    def collect_report(self, d: Device):
        if d.status != "device":
            raise RuntimeError("Rapor oluşturmak için cihazın ADB üzerinden bağlı ve yetkilendirilmiş olması gerekir.")
        report_id = "HV-" + datetime.now().strftime("%Y%m%d") + "-" + uuid.uuid4().hex[:6].upper()
        timestamp = datetime.now().astimezone().isoformat(timespec="seconds")
        props_raw = run_adb(["shell", "getprop"], d.serial, timeout=20)
        packages_raw = run_adb(["shell", "pm", "list", "packages", "-3"], d.serial, timeout=25)
        packages = sorted(x.replace("package:", "").strip() for x in packages_raw.splitlines() if x.startswith("package:"))
        try:
            mem = run_adb(["shell", "cat", "/proc/meminfo"], d.serial)
            mem_total = next((x.strip() for x in mem.splitlines() if x.startswith("MemTotal:")), "Bilinmiyor")
        except Exception:
            mem_total = "Bilinmiyor"
        try:
            disk = run_adb(["shell", "df", "-h", "/data"], d.serial)
        except Exception:
            disk = "Bilinmiyor"
        report = {
            "report_id": report_id, "created_at": timestamp,
            "device": asdict(d), "scope": ["Cihaz özellikleri", "Android build properties", "Kullanıcı tarafından yüklenen paket adları", "Temel bellek ve depolama özeti"],
            "memory_total": mem_total, "data_storage": disk,
            "installed_user_packages": packages, "build_properties": props_raw
        }
        self.state.setdefault("activity", []).append(f"{timestamp} · {report_id} · {d.model} · Rapor oluşturuldu")
        write_state(self.state)
        return report

    def export_dialog(self):
        d = self.selected
        if not d or d.status != "device":
            QMessageBox.information(self, "Cihaz gerekli", "Önce bağlı ve yetkilendirilmiş bir cihaz seçin.")
            return
        msg = ("Kapsamlı teknik cihaz raporu oluşturulacak.\n\n"
               "Rapor; cihaz/build özelliklerini, temel bellek ve depolama özetini ve kullanıcı tarafından yüklenen uygulamaların paket adlarını içerebilir.\n\n"
               "E-posta içerikleri, mesajlar, kişiler, parolalar, oturum belirteçleri ve özel uygulama verileri alınmaz. Rapor yalnızca bu bilgisayara kaydedilir. Paylaşmadan önce içeriğini inceleyin.\n\n"
               "Devam etmek istiyor musunuz?")
        if QMessageBox.question(self, "Rapor oluşturma izni", msg, QMessageBox.Yes | QMessageBox.No, QMessageBox.No) != QMessageBox.Yes:
            return
        try:
            report = self.collect_report(d)
            self.telemetry_state.setText("Son rapor: " + report["report_id"])
            self.save_report(report)
        except Exception as e:
            QMessageBox.critical(self, "Rapor oluşturulamadı", str(e))

    def save_report(self, report):
        choice = QMessageBox(self)
        choice.setWindowTitle("Dışa aktarma biçimi")
        choice.setText("Raporu hangi biçimde kaydetmek istersiniz?")
        raw = choice.addButton("RAW TXT", QMessageBox.AcceptRole)
        pretty = choice.addButton("Düzenli TXT", QMessageBox.AcceptRole)
        pdf = choice.addButton("PDF", QMessageBox.AcceptRole)
        choice.addButton("İptal", QMessageBox.RejectRole)
        choice.exec()
        clicked = choice.clickedButton()
        if clicked not in (raw, pretty, pdf):
            return
        ext = ".pdf" if clicked is pdf else ".txt"
        default = f"{report['report_id']}_{report['device']['model']}{ext}"
        path, _ = QFileDialog.getSaveFileName(self, "Raporu kaydet", str(Path.home() / "Documents" / default),
                                               "PDF (*.pdf)" if ext == ".pdf" else "Metin dosyası (*.txt)")
        if not path: return
        if clicked is raw:
            content = json.dumps(report, ensure_ascii=False, indent=2)
            Path(path).write_text(content, encoding="utf-8")
        elif clicked is pretty:
            Path(path).write_text(self.pretty_text(report), encoding="utf-8")
        else:
            self.write_pdf(path, report)
        QMessageBox.information(self, "Dışa aktarma tamamlandı", f"Rapor kaydedildi:\n{path}")

    def pretty_text(self, r):
        d = r["device"]
        return (
            "HNvelvet ProDevice — CİHAZ RAPORU\n"
            + "=" * 58 + "\n"
            + f"Rapor numarası : {r['report_id']}\nOluşturulma    : {r['created_at']}\n\n"
            + "CİHAZ\n" + "-" * 58 + "\n"
            + f"Model          : {d['model']}\nÜretici        : {d['manufacturer']}\nMarka          : {d['brand']}\nSeri            : {d['serial']}\n"
            + f"Android        : {d['android']}\nBuild          : {d['build']}\nSDK            : {d['sdk']}\n\n"
            + "DONANIM ÖZETİ\n" + "-" * 58 + f"\nBellek         : {r['memory_total']}\nDepolama       :\n{r['data_storage']}\n\n"
            + f"UYGULAMALAR ({len(r['installed_user_packages'])})\n" + "-" * 58 + "\n"
            + "\n".join(r["installed_user_packages"]) + "\n\n"
            + "GİZLİLİK NOTU\n" + "-" * 58 + "\n"
            + "Bu rapor teknik tanılama verileri içerir. Özel uygulama verileri, e-posta içerikleri ve parolalar alınmamıştır.\n"
        )

    def write_pdf(self, path, report):
        doc = QTextDocument()
        doc.setDefaultFont(QFont(self.font_family, 10))
        d = report["device"]
        packages = "".join(f"<li>{escape(p)}</li>" for p in report["installed_user_packages"])
        html = f"""
        <html><head><style>
        body {{ font-family: '{self.font_family}'; color:#20232a; }}
        h1 {{ color:#1769d2; font-size:22pt; }}
        h2 {{ font-size:13pt; margin-top:22px; border-bottom:1px solid #dfe4ec; padding-bottom:6px; }}
        .muted {{ color:#78818f; font-size:9pt; }}
        .meta {{ background:#f3f6fb; padding:12px; }}
        li {{ margin:3px 0; }}
        </style></head><body>
        <h1>HNvelvet ProDevice</h1><p class="muted">CİHAZ RAPORU · {escape(report['report_id'])}</p>
        <div class="meta"><b>{escape(d['model'])}</b><br>{escape(d['serial'])}<br>Oluşturulma: {escape(report['created_at'])}</div>
        <h2>Üst bakış</h2><p>Üretici: {escape(d['manufacturer'])}<br>Marka: {escape(d['brand'])}<br>Android: {escape(d['android'])}<br>Build: {escape(d['build'])}<br>SDK: {escape(d['sdk'])}</p>
        <h2>Donanım özeti</h2><p>Bellek: {escape(report['memory_total'])}</p><pre>{escape(report['data_storage'])}</pre>
        <h2>Uygulamalar ({len(report['installed_user_packages'])})</h2><ul>{packages}</ul>
        <h2>Gizlilik</h2><p class="muted">Bu rapor teknik tanılama verileri içerir. E-posta içerikleri, mesajlar, kişiler, parolalar, oturum belirteçleri veya özel uygulama verileri alınmamıştır. Paylaşmadan önce raporu inceleyin.</p>
        </body></html>"""
        doc.setHtml(html)
        printer = QPrinter(QPrinter.HighResolution)
        printer.setOutputFormat(QPrinter.PdfFormat)
        printer.setOutputFileName(path)
        doc.print_(printer)


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("HNvelvet ProDevice")
    window = ProDevice()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
