from __future__ import annotations

from core import *
from PySide6.QtGui import QIcon
from PySide6.QtCore import QSize
from PySide6.QtWidgets import (
    QScrollArea, QGridLayout, QMenu, QInputDialog, QCheckBox,
    QButtonGroup, QToolButton
)

ICON_DIR = APP_DIR / "icons"


def app_icon(name: str) -> QIcon:
    path = ICON_DIR / f"{name}.svg"
    return QIcon(str(path)) if path.is_file() else QIcon()


def make_card(title: str, description: str = ""):
    card = QFrame()
    card.setObjectName("surfaceCard")
    layout = QVBoxLayout(card)
    layout.setContentsMargins(22, 20, 22, 20)
    layout.setSpacing(9)
    heading = QLabel(title)
    heading.setObjectName("cardTitle")
    layout.addWidget(heading)
    if description:
        body = QLabel(description)
        body.setObjectName("muted")
        body.setWordWrap(True)
        layout.addWidget(body)
    return card, layout


class BusinessDevice(ProDevice):
    """HNvelvet ProDevice: Apple Business-inspired Android fleet interface."""

    NAV_ITEMS = [
        ("Cihazlar", "nav-devices"),
        ("Aktivite", "folder"),
        ("Yetki", "nav-authorization"),
        ("Cihaz grupları", "nav-groups"),
        ("Telemetri", "nav-telemetry"),
        ("Ayarlar", "nav-settings"),
        ("Bilgi", "nav-info"),
    ]

    def stylesheet(self):
        return f"""
        * {{
            font-family: "{self.font_family}";
            font-size: 13px;
        }}
        QMainWindow, QWidget {{
            background: #f5f5f7;
            color: #1d1d1f;
        }}
        QLabel {{ background: transparent; }}
        QFrame#sidebar {{
            background: #fbfbfd;
            border-right: 1px solid #e8e8ed;
        }}
        QFrame#devicepane {{
            background: #ffffff;
            border-right: 1px solid #e8e8ed;
        }}
        QFrame#surfaceCard {{
            background: #ffffff;
            border: 1px solid #e7e7eb;
            border-radius: 13px;
        }}
        QLabel#brand {{
            color: #1d1d1f;
            font-size: 23px;
            font-weight: 750;
            letter-spacing: -0.8px;
        }}
        QLabel#section {{
            color: #86868b;
            font-size: 10px;
            font-weight: 700;
            letter-spacing: 1.1px;
        }}
        QLabel#muted {{
            color: #86868b;
            font-size: 12px;
        }}
        QLabel#cardTitle {{
            color: #1d1d1f;
            font-size: 16px;
            font-weight: 700;
        }}
        QLabel#pageTitle {{
            color: #1d1d1f;
            font-size: 29px;
            font-weight: 750;
            letter-spacing: -1px;
        }}
        QLabel#metricValue {{
            color: #1d1d1f;
            font-size: 21px;
            font-weight: 700;
        }}
        QPushButton {{
            border: 0;
            border-radius: 8px;
            padding: 9px 11px;
            background: transparent;
            color: #424245;
            text-align: left;
            font-size: 13px;
        }}
        QPushButton:hover {{ background: #f0f0f2; }}
        QPushButton#sideNav {{
            min-height: 21px;
            padding: 9px 11px;
            border-radius: 8px;
            color: #3a3a3c;
            font-weight: 500;
        }}
        QPushButton#sideNav:hover {{ background: #f0f0f2; }}
        QPushButton#sideNav[selected="true"] {{
            background: #e8f1ff;
            color: #06c;
            font-weight: 650;
        }}
        QPushButton#primary {{
            background: #0071e3;
            color: #ffffff;
            font-weight: 650;
            padding: 10px 16px;
        }}
        QPushButton#primary:hover {{ background: #0077ed; }}
        QPushButton#primary:disabled {{
            background: #c7d8ed;
            color: #ffffff;
        }}
        QPushButton#secondary {{
            background: #f1f1f3;
            color: #1d1d1f;
            font-weight: 600;
        }}
        QPushButton#secondary:hover {{ background: #e6e6e9; }}
        QPushButton#quiet {{
            background: transparent;
            color: #06c;
            padding: 6px 4px;
        }}
        QListWidget {{
            border: 0;
            outline: 0;
            background: transparent;
            padding: 3px;
        }}
        QListWidget::item {{
            min-height: 46px;
            padding: 8px 10px;
            margin: 2px 0;
            border-radius: 8px;
            color: #1d1d1f;
        }}
        QListWidget::item:hover {{ background: #f5f5f7; }}
        QListWidget::item:selected {{
            background: #e8f1ff;
            color: #06c;
        }}
        QLineEdit {{
            background: #f5f5f7;
            border: 1px solid #e7e7eb;
            border-radius: 8px;
            padding: 10px 11px;
            color: #1d1d1f;
            selection-background-color: #b8d7ff;
        }}
        QPlainTextEdit {{
            background: #fafafa;
            border: 1px solid #e7e7eb;
            border-radius: 9px;
            padding: 12px;
            color: #3a3a3c;
            font-size: 12px;
        }}
        QCheckBox {{ spacing: 8px; color: #424245; }}
        QProgressBar {{
            border: 0;
            background: #eeeeF0;
            border-radius: 4px;
            height: 7px;
            text-align: center;
        }}
        QProgressBar::chunk {{
            background: #0071e3;
            border-radius: 4px;
        }}
        QMenu {{
            background: #ffffff;
            border: 1px solid #e5e5e8;
            border-radius: 10px;
            padding: 5px;
        }}
        QMenu::item {{
            padding: 9px 30px 9px 12px;
            border-radius: 6px;
        }}
        QMenu::item:selected {{ background: #f1f1f3; }}
        """

    def build_ui(self):
        central = QWidget()
        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # Main navigation rail
        self.sidebar = QFrame()
        self.sidebar.setObjectName("sidebar")
        self.sidebar.setFixedWidth(224)
        side = QVBoxLayout(self.sidebar)
        side.setContentsMargins(17, 25, 17, 18)
        side.setSpacing(5)

        brand = QLabel("HNvelvet")
        brand.setObjectName("brand")
        side.addWidget(brand)
        product = QLabel("PRODEVICE")
        product.setObjectName("section")
        side.addWidget(product)
        side.addSpacing(24)

        self.nav_buttons = {}
        for name, icon_name in self.NAV_ITEMS:
            button = QPushButton(name)
            button.setObjectName("sideNav")
            button.setIcon(app_icon(icon_name))
            button.setIconSize(QSize(19, 19))
            button.setCursor(Qt.PointingHandCursor)
            button.clicked.connect(lambda checked=False, n=name: self.navigate(n))
            side.addWidget(button)
            self.nav_buttons[name] = button

        side.addStretch()
        org_title = QLabel("KURULUM")
        org_title.setObjectName("section")
        side.addWidget(org_title)
        org_label = QLabel("Yerel cihaz yönetimi")
        org_label.setObjectName("muted")
        side.addWidget(org_label)
        version = QLabel("HNvelvet Systems  ·  0.5.0")
        version.setObjectName("muted")
        side.addSpacing(12)
        side.addWidget(version)

        # Device list column
        self.devicepane = QFrame()
        self.devicepane.setObjectName("devicepane")
        self.devicepane.setFixedWidth(292)
        devices = QVBoxLayout(self.devicepane)
        devices.setContentsMargins(17, 25, 17, 18)
        devices.setSpacing(10)

        title_row = QHBoxLayout()
        device_title = QLabel("Cihazlar")
        device_title.setStyleSheet("font-size:18px;font-weight:700;")
        title_row.addWidget(device_title)
        title_row.addStretch()
        self.device_count = QLabel("0")
        self.device_count.setObjectName("muted")
        title_row.addWidget(self.device_count)
        devices.addLayout(title_row)

        self.search = QLineEdit()
        self.search.setPlaceholderText("Cihazlarda ara")
        self.search.setClearButtonEnabled(True)
        self.search.textChanged.connect(self.filter_devices)
        devices.addWidget(self.search)

        self.device_status = QLabel("Bağlantılar kontrol ediliyor…")
        self.device_status.setObjectName("muted")
        devices.addWidget(self.device_status)

        self.device_list = QListWidget()
        self.device_list.currentRowChanged.connect(self.select_device)
        devices.addWidget(self.device_list, 1)

        bottom_row = QHBoxLayout()
        self.refresh_button = QPushButton("Yenile")
        self.refresh_button.setObjectName("secondary")
        self.refresh_button.setIcon(app_icon("refresh"))
        self.refresh_button.clicked.connect(self.refresh_devices)
        bottom_row.addWidget(self.refresh_button, 1)
        devices.addLayout(bottom_row)

        self.stack = QStackedWidget()
        self.overview = self.make_overview()
        self.other_page = self.make_other_page()
        self.stack.addWidget(self.overview)
        self.stack.addWidget(self.other_page)
        self.focus_page = self.make_focus_page()
        self.stack.addWidget(self.focus_page)

        root.addWidget(self.sidebar)
        root.addWidget(self.devicepane)
        root.addWidget(self.stack, 1)
        self.setCentralWidget(central)
        self.navigate("Cihazlar")

    def make_overview(self):
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(34, 29, 34, 30)
        layout.setSpacing(17)

        top = QHBoxLayout()
        crumb = QLabel("KURULUM  /  CİHAZLAR")
        crumb.setObjectName("section")
        top.addWidget(crumb)
        top.addStretch()
        self.connection_badge = QLabel("Bağlantı bekleniyor")
        self.connection_badge.setStyleSheet(
            "color:#86868b;background:#f1f1f3;padding:6px 10px;border-radius:12px;font-size:11px;font-weight:650;"
        )
        self.connection_icon = QLabel()
        self.connection_icon.setFixedSize(22, 22)
        top.addWidget(self.connection_icon)
        top.addWidget(self.connection_badge)
        layout.addLayout(top)

        title_row = QHBoxLayout()
        title_col = QVBoxLayout()
        self.device_name = QLabel("Henüz cihaz seçilmedi")
        self.device_name.setObjectName("pageTitle")
        self.device_serial = QLabel("Bir Android cihaz bağlayın.")
        self.device_serial.setObjectName("muted")
        title_col.addWidget(self.device_name)
        title_col.addWidget(self.device_serial)
        title_row.addLayout(title_col, 1)

        self.power_btn = QPushButton("Güç seçenekleri")
        self.power_btn.setObjectName("secondary")
        self.power_btn.setIcon(app_icon("power"))
        self.power_btn.clicked.connect(self.power_menu)
        title_row.addWidget(self.power_btn, 0, Qt.AlignRight | Qt.AlignVCenter)

        self.report_btn = QPushButton("Rapor oluştur")
        self.report_btn.setObjectName("primary")
        self.report_btn.setIcon(app_icon("export"))
        self.report_btn.clicked.connect(self.export_dialog)
        title_row.addWidget(self.report_btn, 0, Qt.AlignRight | Qt.AlignVCenter)
        layout.addLayout(title_row)

        metrics = QGridLayout()
        metrics.setHorizontalSpacing(12)
        metrics.setVerticalSpacing(12)
        self.metric_labels = {}
        for index, (key, caption) in enumerate([
            ("Model", "CİHAZ MODELİ"),
            ("Android sürümü", "ANDROID SÜRÜMÜ"),
            ("Üretici", "ÜRETİCİ"),
        ]):
            card, card_layout = make_card(caption)
            value = QLabel("—")
            value.setObjectName("metricValue")
            value.setWordWrap(True)
            card_layout.addWidget(value)
            self.metric_labels[key] = value
            metrics.addWidget(card, 0, index)
        layout.addLayout(metrics)

        info_card, info_layout = make_card("Aygıt bilgileri", "Seçili Android aygıtının ADB üzerinden erişilebilen temel bilgileri.")
        detail_grid = QGridLayout()
        detail_grid.setHorizontalSpacing(34)
        detail_grid.setVerticalSpacing(16)
        self.detail_labels = {}
        fields = [
            "Üretici", "Marka", "Seri", "Model",
            "İşletim sistemi", "Android sürümü", "Build numarası", "SDK"
        ]
        for i, key in enumerate(fields):
            cell = QVBoxLayout()
            caption = QLabel(key)
            caption.setObjectName("muted")
            value = QLabel("—")
            value.setStyleSheet("font-size:13px;font-weight:650;")
            value.setWordWrap(True)
            cell.addWidget(caption)
            cell.addWidget(value)
            detail_grid.addLayout(cell, i // 4, i % 4)
            self.detail_labels[key] = value
        info_layout.addLayout(detail_grid)
        layout.addWidget(info_card)

        telemetry_card, telemetry_layout = make_card(
            "Telemetri ve raporlama",
            "Cihaz özelliklerini, temel bellek/depolama özetini ve kullanıcı tarafından yüklenmiş paket adlarını yerel rapor olarak dışa aktarın."
        )
        row = QHBoxLayout()
        self.telemetry_state = QLabel("Henüz rapor oluşturulmadı")
        self.telemetry_state.setObjectName("muted")
        row.addWidget(self.telemetry_state)
        row.addStretch()
        more = QPushButton("Raporlama ayrıntıları")
        more.setObjectName("quiet")
        more.clicked.connect(lambda: self.navigate("Telemetri"))
        row.addWidget(more)
        telemetry_layout.addLayout(row)
        layout.addWidget(telemetry_card)
        layout.addStretch()

        scroll.setWidget(page)
        return scroll

    def make_other_page(self):
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        self.other_content = QWidget()
        self.other_layout = QVBoxLayout(self.other_content)
        self.other_layout.setContentsMargins(34, 30, 34, 30)
        self.other_layout.setSpacing(16)
        self.other_title = QLabel()
        self.other_title.setObjectName("pageTitle")
        self.other_desc = QLabel()
        self.other_desc.setObjectName("muted")
        self.other_desc.setWordWrap(True)
        self.other_layout.addWidget(self.other_title)
        self.other_layout.addWidget(self.other_desc)
        self.other_layout.addStretch()
        scroll.setWidget(self.other_content)
        return scroll

    def clear_other_content(self):
        if hasattr(self, "telemetry_page_button"):
            delattr(self, "telemetry_page_button")
        while self.other_layout.count() > 2:
            item = self.other_layout.takeAt(2)
            widget = item.widget()
            if widget:
                widget.deleteLater()
            elif item.layout():
                child_layout = item.layout()
                while child_layout.count():
                    child = child_layout.takeAt(0)
                    if child.widget():
                        child.widget().deleteLater()

    def navigate(self, name):
        self.devicepane.show()
        self.current_page = name
        for nav_name, button in self.nav_buttons.items():
            selected = nav_name == name
            button.setProperty("selected", "true" if selected else "false")
            button.style().unpolish(button)
            button.style().polish(button)

        if name == "Cihazlar":
            self.stack.setCurrentWidget(self.overview)
            return

        self.stack.setCurrentWidget(self.other_page)
        self.clear_other_content()
        self.other_title.setText(name)

        descriptions = {
            "Aktivite": "Bu uygulamada gerçekleştirilen bağlantı ve raporlama işlemlerinin yerel geçmişi.",
            "Yetki": "ADB bağlantı durumu ve Android aygıtında kullanıcı tarafından verilen USB hata ayıklama izni.",
            "Cihaz grupları": "Cihazları kendi çalışma alanınıza göre gruplandırın. Gruplar bu bilgisayarda saklanır.",
            "Telemetri": "Teknik raporların kapsamını inceleyin ve dışa aktarım başlatın.",
            "Ayarlar": "ProDevice uygulamasının yerel çalışma tercihleri.",
            "Bilgi": "HNvelvet ProDevice · Android cihaz yönetimi."
        }
        self.other_desc.setText(descriptions.get(name, ""))

        if name == "Aktivite":
            entries = self.state.get("activity", [])
            card, lay = make_card("Son işlemler", "Geçmiş yalnızca bu bilgisayardaki yerel kayıt dosyasından okunur.")
            text_area = QPlainTextEdit()
            text_area.setReadOnly(True)
            text_area.setPlainText("\n".join(entries[-150:]) or "Henüz kaydedilmiş işlem yok.")
            lay.addWidget(text_area)
            self.other_layout.insertWidget(2, card)

        elif name == "Yetki":
            d = self.selected
            status = d.status if d else "Cihaz seçilmedi"
            model = d.model if d else "—"
            serial = d.serial if d else "—"
            card, lay = make_card("Bağlantı ve izin durumu")
            for label, value in [
                ("Seçili aygıt", model),
                ("Seri numarası", serial),
                ("ADB durumu", status),
            ]:
                row = QHBoxLayout()
                left = QLabel(label)
                left.setObjectName("muted")
                right = QLabel(value)
                right.setStyleSheet("font-weight:650;")
                row.addWidget(left)
                row.addStretch()
                row.addWidget(right)
                lay.addLayout(row)
            help_card, help_layout = make_card(
                "USB hata ayıklama izni",
                "Android cihazında Geliştirici seçenekleri içinden USB hata ayıklamayı açın. Telefon ekranda bu bilgisayara izin verme penceresi gösterdiğinde bilgisayarı doğrulayın. ProDevice izinleri gizlice vermez veya Android güvenlik onayını atlatmaz."
            )
            self.other_layout.insertWidget(2, card)
            self.other_layout.insertWidget(3, help_card)

        elif name == "Cihaz grupları":
            groups = self.state.setdefault("device_groups", [])
            card, lay = make_card("Gruplar", "Grup kayıtları yereldir; henüz otomatik cihaz ataması yapılmaz.")
            group_list = QListWidget()
            for group in groups:
                group_list.addItem(QListWidgetItem(str(group)))
            if not groups:
                group_list.addItem("Henüz grup oluşturulmadı.")
            lay.addWidget(group_list)
            add_button = QPushButton("Grup oluştur")
            add_button.setObjectName("primary")
            add_button.clicked.connect(self.create_group)
            lay.addWidget(add_button, 0, Qt.AlignLeft)
            self.other_layout.insertWidget(2, card)

        elif name == "Telemetri":
            card, lay = make_card(
                "Teknik raporlar",
                "Raporlar cihaz özellikleri, Android build bilgileri, temel bellek ve depolama özeti ile kullanıcı tarafından yüklenen uygulama paket adlarını içerebilir."
            )
            privacy = QLabel(
                "Gizlilik: E-posta içerikleri, mesajlar, kişiler, parolalar, oturum belirteçleri ve özel uygulama verileri alınmaz. "
                "Raporlar sunucuya gönderilmez; seçtiğiniz yerel dosyaya kaydedilir."
            )
            privacy.setWordWrap(True)
            privacy.setStyleSheet("color:#3a3a3c;font-size:12px;")
            lay.addWidget(privacy)
            self.telemetry_page_button = QPushButton("Seçili cihaz için rapor oluştur")
            self.telemetry_page_button.setObjectName("primary")
            self.telemetry_page_button.setEnabled(bool(self.selected and self.selected.status == "device"))
            self.telemetry_page_button.clicked.connect(self.export_dialog)
            lay.addWidget(self.telemetry_page_button, 0, Qt.AlignLeft)
            self.other_layout.insertWidget(2, card)

        elif name == "Ayarlar":
            card, lay = make_card("Uygulama tercihleri", "Bağlantı denetimi ve yerel kayıtlar.")
            refresh_label = QLabel("Cihaz listesi yaklaşık 4 saniyede bir yenilenir.")
            refresh_label.setObjectName("muted")
            lay.addWidget(refresh_label)
            refresh = QPushButton("Cihaz listesini şimdi yenile")
            refresh.setObjectName("secondary")
            refresh.clicked.connect(self.refresh_devices)
            lay.addWidget(refresh, 0, Qt.AlignLeft)
            self.other_layout.insertWidget(2, card)

        elif name == "Bilgi":
            card, lay = make_card("HNvelvet ProDevice", "Android cihaz yönetimi için yerel masaüstü uygulaması.")
            for line in [
                "Sürüm: 0.5.0",
                "Arayüz: Apple Business benzeri sade kurumsal yerleşim",
                "Bağlantı: Android Debug Bridge (ADB)",
                "Raporlar: RAW TXT, düzenli TXT ve PDF",
            ]:
                label = QLabel(line)
                label.setStyleSheet("font-size:12px;color:#3a3a3c;")
                lay.addWidget(label)
            self.other_layout.insertWidget(2, card)

        self.other_layout.addStretch()

    def create_group(self):
        name, ok = QInputDialog.getText(self, "Yeni grup", "Grup adı:")
        name = name.strip()
        if not ok or not name:
            return
        groups = self.state.setdefault("device_groups", [])
        if name.casefold() in [str(x).casefold() for x in groups]:
            QMessageBox.information(self, "Grup mevcut", "Bu isimde bir grup zaten var.")
            return
        groups.append(name)
        write_state(self.state)
        self.navigate("Cihaz grupları")

    def populate_device_list(self):
        current_serial = self.selected.serial if self.selected else None
        self.device_list.blockSignals(True)
        self.device_list.clear()
        for device in self.devices:
            if device.status == "device":
                status = "Bağlı"
            elif device.status == "unauthorized":
                status = "İzin bekleniyor"
            elif device.status == "offline":
                status = "Çevrimdışı"
            else:
                status = "Bağlı değil"
            item = QListWidgetItem(f"{self.display_name(device)}\n{status}  ·  {device.serial}")
            item.setData(Qt.UserRole, device.serial)
            self.device_list.addItem(item)
            row = QWidget()
            row_layout = QHBoxLayout(row)
            row_layout.setContentsMargins(8, 2, 4, 2)
            label = QLabel(item.text())
            label.setWordWrap(True)
            row_layout.addWidget(label, 1)
            more = QPushButton("⋯")
            more.setFixedWidth(32)
            more.setToolTip("Cihaz seçenekleri")
            more.clicked.connect(lambda checked=False, d=device, b=more: self.device_menu(d, b))
            row_layout.addWidget(more)
            item.setSizeHint(row.sizeHint())
            self.device_list.setItemWidget(item, row)
            if device.serial == current_serial:
                self.device_list.setCurrentItem(item)
        self.device_list.blockSignals(False)
        self.device_count.setText(str(len(self.devices)))
        if self.device_list.currentRow() < 0 and self.devices:
            self.device_list.setCurrentRow(0)

    def update_details(self, device):
        self.device_name.setText(self.display_name(device))
        self.device_serial.setText(f"{device.serial}  ·  {device.manufacturer}")
        active = device.status == "device"
        status_text = "Bağlı" if active else (
            "İzin bekleniyor" if device.status == "unauthorized" else
            "Çevrimdışı" if device.status == "offline" else "Bağlı değil"
        )
        color = "#248a3d" if active else "#b7791f" if device.status == "unauthorized" else "#86868b"
        self.connection_icon.setPixmap(app_icon("auth" if active else "noauth").pixmap(22, 22))
        self.connection_badge.setText(status_text)
        self.connection_badge.setStyleSheet(
            f"color:{color};background:#f1f1f3;padding:6px 10px;border-radius:12px;font-size:11px;font-weight:650;"
        )
        values = {
            "Üretici": device.manufacturer,
            "Marka": device.brand,
            "Seri": device.serial,
            "Model": device.model,
            "İşletim sistemi": device.build,
            "Android sürümü": device.android,
            "Build numarası": device.build,
            "SDK": device.sdk,
        }
        for key, label in self.detail_labels.items():
            label.setText(values.get(key, "—"))
        for key in ("Model", "Android sürümü", "Üretici"):
            self.metric_labels[key].setText(values.get(key, "—"))
        self.report_btn.setEnabled(active)
        self.power_btn.setEnabled(active)
        if hasattr(self, "telemetry_page_button"):
            self.telemetry_page_button.setEnabled(active)

    def show_no_device(self, message):
        self.selected = None
        self.device_name.setText("Cihaz bulunamadı")
        self.device_serial.setText(message)
        self.connection_icon.setPixmap(app_icon("notavab").pixmap(22, 22))
        self.connection_badge.setText("Bağlantı yok")
        self.connection_badge.setStyleSheet(
            "color:#86868b;background:#f1f1f3;padding:6px 10px;border-radius:12px;font-size:11px;font-weight:650;"
        )
        for label in self.detail_labels.values():
            label.setText("—")
        for label in self.metric_labels.values():
            label.setText("—")
        self.report_btn.setEnabled(False)
        self.power_btn.setEnabled(False)
        if hasattr(self, "telemetry_page_button"):
            self.telemetry_page_button.setEnabled(False)

    def filter_devices(self, text):
        value = text.casefold().strip()
        for index in range(self.device_list.count()):
            item = self.device_list.item(index)
            item.setHidden(value not in item.text().casefold())


    def display_name(self, device):
        return self.state.get("device_names", {}).get(device.serial, device.model)

    def device_menu(self, device, button):
        menu = QMenu(self)
        focus = menu.addAction("Odak")
        rename = menu.addAction("İsim değiştir")
        remove = menu.addAction("Sil")
        chosen = menu.exec(button.mapToGlobal(button.rect().bottomLeft()))
        if chosen == focus:
            self.selected = device
            self.update_details(device)
            self.focus_device()
        elif chosen == rename:
            name, ok = QInputDialog.getText(self, "İsim değiştir", "Cihaz adı:", text=self.display_name(device))
            if ok and name.strip():
                self.state.setdefault("device_names", {})[device.serial] = name.strip()
                write_state(self.state)
                self.populate_device_list()
                if self.selected:
                    self.update_details(self.selected)
        elif chosen == remove:
            answer = QMessageBox.question(self, "Cihaz kaydını sil",
                "Bu cihazın yerel kaydı silinsin mi? Telefonda veri silinmez. Bağlıysa yeniden listelenebilir.",
                QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
            if answer == QMessageBox.Yes:
                self.state.get("known_devices", {}).pop(device.serial, None)
                self.state.get("device_names", {}).pop(device.serial, None)
                write_state(self.state)
                self.refresh_devices()

    def make_focus_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(32, 28, 32, 24)
        layout.setSpacing(14)
        top = QHBoxLayout()
        back = QPushButton("‹  Geri")
        back.setObjectName("secondary")
        back.clicked.connect(lambda: self.navigate("Cihazlar"))
        top.addWidget(back)
        top.addStretch()
        layout.addLayout(top)
        self.focus_title = QLabel("Odak")
        self.focus_title.setObjectName("pageTitle")
        layout.addWidget(self.focus_title)
        self.focus_status = QLabel()
        self.focus_status.setObjectName("muted")
        layout.addWidget(self.focus_status)
        card, body = make_card("Cihaz işlemleri")
        grid = QGridLayout()
        for i, name in enumerate(("Temproot", "BROM", "Preloader", "Tanılama")):
            button = QPushButton(name)
            button.setObjectName("secondary")
            button.clicked.connect(lambda checked=False, n=name: self.focus_action(n))
            grid.addWidget(button, i // 2, i % 2)
        body.addLayout(grid)
        layout.addWidget(card)
        self.focus_log = QPlainTextEdit()
        self.focus_log.setReadOnly(True)
        layout.addWidget(self.focus_log, 1)
        row = QHBoxLayout()
        self.adb_input = QLineEdit()
        self.adb_input.setPlaceholderText("adb komutu gönder...")
        self.adb_input.returnPressed.connect(self.send_focus_command)
        row.addWidget(self.adb_input, 1)
        send = QPushButton("Gönder")
        send.setObjectName("primary")
        send.clicked.connect(self.send_focus_command)
        row.addWidget(send)
        layout.addLayout(row)
        return page

    def focus_device(self):
        if not self.selected:
            return
        self.devicepane.hide()
        self.stack.setCurrentWidget(self.focus_page)
        self.focus_title.setText(self.display_name(self.selected))
        self.focus_status.setText("Odak  ·  " + self.selected.serial)
        self.focus_status.setToolTip("Seçili cihazın yerel çalışma alanı")
        self.focus_log.clear()

    def send_focus_command(self):
        import shlex
        d = self.selected
        if not d or d.status != "device":
            self.focus_log.appendPlainText("Yetkilendirilmiş ADB bağlantısı gerekli.")
            return
        command = self.adb_input.text().strip()
        if not command:
            return
        try:
            args = shlex.split(command)
            if args and args[0].lower() in ("adb", "adb.exe"):
                args.pop(0)
            if not args:
                return
            self.focus_log.appendPlainText("> " + command)
            output = run_adb(args, d.serial, timeout=20)
            self.focus_log.appendPlainText(output or "(çıktı yok)")
        except Exception as error:
            self.focus_log.appendPlainText("Hata: " + str(error))
        self.adb_input.clear()

    def focus_action(self, name):
        d = self.selected
        if not d:
            return
        if name == "Tanılama":
            if d.status != "device":
                self.focus_log.appendPlainText("Tanılama için yetkilendirilmiş ADB bağlantısı gerekli.")
                return
            try:
                run_adb(["shell", "am", "start", "-a", "android.settings.DEVICE_INFO_SETTINGS"], d.serial)
                self.focus_log.appendPlainText("Hakkında ekranı açıldı. Kernel sürümü menüsü üreticiye göre değişir.")
            except Exception as error:
                self.show_focus_help(name, str(error))
            return
        self.show_focus_help(name)

    def show_focus_help(self, name, error=""):
        descriptions = {
            "Temproot": "Geçici root desteği cihaz modeline, yazılıma ve güvenlik yamasına bağlıdır. Bu sürümde doğrulanmış bir profil yok; otomatik işlem yapılmadı.",
            "BROM": "BROM, bazı MediaTek cihazlarda bulunan bir önyükleme modudur. ADB bağlantısı bu modu garanti etmez. Cihazın resmi servis belgelerindeki modele özel yöntemi kontrol edin.",
            "Preloader": "Preloader modu MediaTek cihazlarda modele göre değişir. ADB ile bu moda geçiş garanti edilemez. Üreticinin modele özel servis belgelerini kontrol edin.",
            "Tanılama": "Ayarlar > Telefon hakkında bölümünü açın. Kernel sürümüne dokununca açılan menü bazı üretici yazılımlarında bulunur; menü adı ve erişimi değişebilir."
        }
        dialog = QMessageBox(self)
        dialog.setWindowTitle(name + " · Yardım")
        dialog.setIcon(QMessageBox.Information)
        dialog.setText(descriptions.get(name, "Bu işlem için doğrulanmış bir profil yok."))
        dialog.setInformativeText(
            "Uyumsuz servis araçları veri kaybına veya cihazın açılmamasına yol açabilir. "
            "Bu sürüm otomatik root, BROM veya Preloader işlemi uygulamaz."
            + ("\\n\\nHata: " + error if error else "")
        )
        dialog.exec()

    def power_menu(self):
        device = self.selected
        if not device or device.status != "device":
            QMessageBox.information(self, "Cihaz gerekli", "Bağlı ve yetkilendirilmiş bir Android cihaz seçin.")
            return

        menu = QMenu(self)
        actions = [
            ("Yeniden başlat", "restart", ["reboot"]),
            ("Fastboot modunda yeniden başlat", "fastboot", ["reboot", "bootloader"]),
            ("Recovery modunda yeniden başlat", "recovery", ["reboot", "recovery"]),
            ("Uyku", "sleep", ["shell", "input", "keyevent", "223"]),
            ("Kapat", "shutdown", ["shell", "reboot", "-p"]),
        ]
        for title, icon_name, args in actions:
            action = menu.addAction(app_icon(icon_name), title)
            action.triggered.connect(
                lambda checked=False, n=title, a=args: self.power_action(n, a)
            )
        menu.exec(self.power_btn.mapToGlobal(self.power_btn.rect().bottomLeft()))

    def power_action(self, name, args):
        device = self.selected
        if not device or device.status != "device":
            return
        answer = QMessageBox.question(
            self, "Güç işlemini onayla",
            f"{device.model} aygıtında “{name}” işlemi gerçekleştirilsin mi?\n\n"
            "Açık çalışmalar kaybolabilir. İşlem yalnızca seçili cihaza gönderilir.",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        if answer != QMessageBox.Yes:
            return
        try:
            run_adb(args, device.serial)
            timestamp = datetime.now().astimezone().isoformat(timespec="seconds")
            self.state.setdefault("activity", []).append(
                f"{timestamp} · {device.model} · {name}"
            )
            write_state(self.state)
            if self.current_page == "Aktivite":
                self.navigate("Aktivite")
        except Exception as error:
            QMessageBox.warning(self, "İşlem başarısız", str(error))


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setApplicationName("HNvelvet ProDevice")
    app.setWindowIcon(app_icon("app-mark"))
    window = BusinessDevice()
    window.show()
    sys.exit(app.exec())
