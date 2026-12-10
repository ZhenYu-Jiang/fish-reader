from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QTabWidget,
                             QWidget, QLabel, QSpinBox, QSlider, QPushButton,
                             QColorDialog, QComboBox, QCheckBox, QGroupBox,
                             QFormLayout, QFontComboBox, QDoubleSpinBox,
                             QDialogButtonBox, QFileDialog, QLineEdit)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QColor, QFontDatabase

BG = "#e8e4db"
BG2 = "#f5f2eb"
WHT = "#fcfaf7"
T1 = "#2b2825"
T2 = "#7a7368"
AC = "#4a7c59"
ACH = "#3d694a"
ACL = "#e8f0e6"
BRD = "#d9d4c9"

STYLE = f"""
    QDialog {{ background: {BG}; color: {T1}; }}
    QLabel {{ color: {T1}; }}
    QTabWidget::pane {{ background: {WHT}; border: 1px solid {BRD};
        border-radius: 8px; padding: 12px; }}
    QTabBar::tab {{ background: transparent; color: {T2}; padding: 8px 24px;
        border: none; margin: 0; }}
    QTabBar::tab:selected {{ color: {AC}; border-bottom: 2px solid {AC}; }}
    QTabBar::tab:hover {{ color: {ACH}; }}
    QSpinBox, QDoubleSpinBox, QComboBox, QFontComboBox {{
        background: {WHT}; color: {T1}; border: 1px solid {BRD};
        border-radius: 6px; padding: 4px 10px; }}
    QSpinBox::up-button, QDoubleSpinBox::up-button {{ border: none; background: transparent; }}
    QSpinBox::down-button, QDoubleSpinBox::down-button {{ border: none; background: transparent; }}
    QComboBox::drop-down {{ border: none; width: 20px; }}
    QComboBox QAbstractItemView {{ background: {WHT}; color: {T1};
        selection-background-color: {ACL}; border: 1px solid {BRD}; }}
    QCheckBox {{ color: {T1}; spacing: 8px; }}
    QCheckBox::indicator {{ width: 16px; height: 16px; border-radius: 4px;
        border: 1px solid {BRD}; background: {WHT}; }}
    QCheckBox::indicator:checked {{ background: {AC}; border-color: {AC}; }}
    QSlider::groove:horizontal {{ background: {BRD}; height: 4px; border-radius: 2px; }}
    QSlider::handle:horizontal {{ background: {AC}; width: 14px; height: 14px;
        margin: -5px 0; border-radius: 7px; }}
    QPushButton {{ background: {WHT}; color: {T1}; border: 1px solid {BRD};
        border-radius: 6px; padding: 6px 20px; }}
    QPushButton:hover {{ background: {ACL}; border-color: {AC}; }}
    QDialogButtonBox QPushButton {{ min-width: 72px; }}
    QGroupBox {{ color: {T1}; border: 1px solid {BRD}; border-radius: 8px;
        margin-top: 12px; padding-top: 16px; }}
    QGroupBox::title {{ subcontrol-origin: margin; left: 12px; padding: 0 8px; }}
"""


class SettingsDialog(QDialog):
    def __init__(self, config: dict, parent=None):
        super().__init__(parent)
        self.setWindowTitle("设置")
        self.setFixedSize(500, 440)
        self.setStyleSheet(STYLE)
        self._config = config.copy()
        self._result_config = config.copy()

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        tabs = QTabWidget()
        tabs.addTab(self._build_reading_tab(), "阅读")
        tabs.addTab(self._build_window_tab(), "窗口")
        tabs.addTab(self._build_about_tab(), "关于")

        layout.addWidget(tabs)

        buttons = QDialogButtonBox(
            QDialogButtonBox.Ok | QDialogButtonBox.Cancel
        )
        buttons.accepted.connect(self._on_accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def _build_reading_tab(self):
        w = QWidget()
        layout = QFormLayout(w)
        layout.setSpacing(14)
        layout.setContentsMargins(20, 20, 20, 20)

        self.font_combo = QFontComboBox()
        self.font_combo.setCurrentFont(
            QFontDatabase().font(self._config.get("font_family", "Noto Serif SC"), "", 12)
        )
        layout.addRow("字体:", self.font_combo)

        self.size_spin = QSpinBox()
        self.size_spin.setRange(10, 48)
        self.size_spin.setValue(self._config.get("font_size", 17))
        layout.addRow("字号:", self.size_spin)

        spacing = self._config.get("line_spacing", 1.8)
        self.spacing_spin = QDoubleSpinBox()
        self.spacing_spin.setRange(1.0, 3.0)
        self.spacing_spin.setSingleStep(0.1)
        self.spacing_spin.setValue(spacing)
        layout.addRow("行距:", self.spacing_spin)

        fc_row = QHBoxLayout()
        fc_btn = QPushButton("选择")
        fc_btn.clicked.connect(self._pick_font_color)
        self.font_color_label = QLabel(self._config.get("font_color", "#2b2825"))
        self.font_color_label.setStyleSheet(
            f"color: {self._config['font_color']}; font-weight: bold; margin-left: 8px;"
        )
        fc_row.addWidget(fc_btn)
        fc_row.addWidget(self.font_color_label)
        fc_row.addStretch()
        layout.addRow("字体色:", fc_row)

        bc_row = QHBoxLayout()
        bc_btn = QPushButton("选择")
        bc_btn.clicked.connect(self._pick_bg_color)
        self.bg_color_label = QLabel(self._config.get("bg_color", "#fcfaf7"))
        self.bg_color_label.setStyleSheet(
            f"color: {self._config['bg_color']}; font-weight: bold; margin-left: 8px;"
        )
        bc_row.addWidget(bc_btn)
        bc_row.addWidget(self.bg_color_label)
        bc_row.addStretch()
        layout.addRow("背景色:", bc_row)

        return w

    def _build_window_tab(self):
        w = QWidget()
        layout = QFormLayout(w)
        layout.setSpacing(14)
        layout.setContentsMargins(20, 20, 20, 20)

        self.opacity_slider = QSlider(Qt.Horizontal)
        self.opacity_slider.setRange(10, 100)
        self.opacity_slider.setValue(int(self._config.get("window_opacity", 1.0) * 100))
        self.opacity_label = QLabel(f"{self.opacity_slider.value()}%")
        self.opacity_label.setStyleSheet(f"color: {T2}; margin-left: 8px;")
        self.opacity_slider.valueChanged.connect(
            lambda v: self.opacity_label.setText(f"{v}%")
        )
        op_row = QHBoxLayout()
        op_row.addWidget(self.opacity_slider)
        op_row.addWidget(self.opacity_label)
        layout.addRow("透明度:", op_row)

        self.always_top = QCheckBox("窗口置顶")
        self.always_top.setChecked(self._config.get("always_on_top", False))
        layout.addRow("", self.always_top)

        self.stealth_mode = QCheckBox("启动时进入隐身模式")
        self.stealth_mode.setChecked(self._config.get("stealth_mode", False))
        layout.addRow("", self.stealth_mode)

        width = self._config.get("window_width", 800)
        height = self._config.get("window_height", 600)
        self.width_spin = QSpinBox()
        self.width_spin.setRange(200, 3840)
        self.width_spin.setValue(width)
        layout.addRow("窗口宽度:", self.width_spin)

        self.height_spin = QSpinBox()
        self.height_spin.setRange(200, 2160)
        self.height_spin.setValue(height)
        layout.addRow("窗口高度:", self.height_spin)

        return w

    def _build_about_tab(self):
        w = QWidget()
        layout = QVBoxLayout(w)
        layout.setAlignment(Qt.AlignCenter)
        layout.setSpacing(12)
        title = QLabel("栖 岸")
        title.setStyleSheet(f"font-size: 24px; font-weight: 300; color: {AC}; letter-spacing: 8px;")
        layout.addWidget(title)
        layout.addWidget(QLabel("v1.0 · Python + PyQt5"))
        layout.addWidget(QLabel("支持本地 TXT 和在线书源"))
        layout.addSpacing(20)
        for line in ["Ctrl+`  隐藏到托盘", "Ctrl+Shift+S  隐身模式",
                      "Ctrl+O  打开小说  |  Ctrl+F  搜索",
                      "← →  翻章  ·  Space  自动滚动",
                      "T  目录  ·  单击左右翻页"]:
            layout.addWidget(QLabel(line))
        return w

    def _pick_font_color(self):
        color = QColorDialog.getColor(
            QColor(self._config["font_color"]), self, "选择字体颜色"
        )
        if color.isValid():
            self._config["font_color"] = color.name()
            self.font_color_label.setText(color.name())
            self.font_color_label.setStyleSheet(
                f"color: {color.name()}; font-weight: bold; margin-left: 8px;"
            )

    def _pick_bg_color(self):
        color = QColorDialog.getColor(
            QColor(self._config["bg_color"]), self, "选择背景颜色"
        )
        if color.isValid():
            self._config["bg_color"] = color.name()
            self.bg_color_label.setText(color.name())
            self.bg_color_label.setStyleSheet(
                f"color: {color.name()}; font-weight: bold; margin-left: 8px;"
            )

    def _on_accept(self):
        self._result_config["font_family"] = self.font_combo.currentFont().family()
        self._result_config["font_size"] = self.size_spin.value()
        self._result_config["line_spacing"] = self.spacing_spin.value()
        self._result_config["font_color"] = self._config["font_color"]
        self._result_config["bg_color"] = self._config["bg_color"]
        self._result_config["window_opacity"] = self.opacity_slider.value() / 100.0
        self._result_config["always_on_top"] = self.always_top.isChecked()
        self._result_config["stealth_mode"] = self.stealth_mode.isChecked()
        self._result_config["window_width"] = self.width_spin.value()
        self._result_config["window_height"] = self.height_spin.value()
        self.accept()

    def get_config(self):
        return self._result_config
