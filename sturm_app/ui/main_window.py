from typing import List, Tuple
import zipfile

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PySide6.QtCore import QSize, Qt, QThread, QTimer, QUrl, Signal
from PySide6.QtGui import QDesktopServices, QFont, QPixmap
from PySide6.QtWidgets import (
    QApplication,
    QFileDialog,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QProgressBar,
    QPushButton,
    QSizePolicy,
    QTextBrowser,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)
from sympy import Poly, latex

from sturm_app.config import AppConfig
from sturm_app.ui.latex_widgets import ClickableLatexLabel
from sturm_app.workers.calculation_worker import CalculationWorker


class MainWindow(QWidget):
    request_calculation = Signal(str, str)

    def __init__(self, config: AppConfig, parent=None):
        super().__init__(parent)
        self.config = config
        self.thread = None
        self.worker = None
        self.last_result = None

        self.setObjectName("RootWindow")
        self.setWindowTitle("Sturm Lab")
        self.resize(1280, 860)
        self.setMinimumSize(920, 620)

        self._resize_debounce = QTimer(self)
        self._resize_debounce.setSingleShot(True)
        self._resize_debounce.setInterval(90)
        self._resize_debounce.timeout.connect(self._refresh_after_layout)
        self._progress_timer = QTimer(self)
        self._progress_timer.setInterval(60)
        self._progress_timer.timeout.connect(self._advance_progress)
        self._progress_value = 0
        self._build_ui()
        self._apply_theme()
        self._set_progress_ready_style()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(18, 18, 18, 18)
        root.setSpacing(14)

        top = QFrame()
        top.setObjectName("hero")
        top_l = QHBoxLayout(top)
        top_l.setContentsMargins(18, 14, 18, 14)

        title_col = QVBoxLayout()
        self.title_label = QLabel("STURM · POLYNOMIAL STUDIO")
        self.title_label.setObjectName("title")
        self.subtitle = QLabel("输入表达式或需求，自动标准化后完成不可约性与实根分析")
        self.subtitle.setObjectName("subtitle")
        title_col.addWidget(self.title_label)
        title_col.addWidget(self.subtitle)
        top_l.addLayout(title_col, 1)

        self.btn_docs = QPushButton("查看文档")
        self.btn_docs.clicked.connect(self.open_principle_pdf)
        self.btn_docs.setObjectName("btnGhost")
        top_l.addWidget(self.btn_docs)
        root.addWidget(top)

        self.status_bar = QProgressBar()
        self.status_bar.setObjectName("statusBar")
        self.status_bar.setRange(0, 100)
        self.status_bar.setValue(0)
        self.status_bar.setTextVisible(True)
        self.status_bar.setFormat("就绪")
        root.addWidget(self.status_bar)

        main_grid = QGridLayout()
        main_grid.setHorizontalSpacing(14)
        main_grid.setVerticalSpacing(14)
        main_grid.setColumnStretch(0, 5)
        main_grid.setColumnStretch(1, 4)
        main_grid.setRowStretch(0, 1)
        root.addLayout(main_grid, 1)

        left_panel = self._build_left_panel()
        right_panel = self._build_right_panel()
        main_grid.addWidget(left_panel, 0, 0)
        main_grid.addWidget(right_panel, 0, 1)
        # 首次布局完成后再定位，避免宽高为0导致按钮跑偏。
        QTimer.singleShot(0, self._position_input_button)
        QTimer.singleShot(0, self._position_overlay_buttons)

    def _build_left_panel(self) -> QWidget:
        panel = QFrame()
        panel.setObjectName("panel")
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        cap = QLabel("输入区")
        cap.setObjectName("cap")
        layout.addWidget(cap)

        self.input_edit = QTextEdit()
        self.input_edit.setPlaceholderText("例：x**4 - x - 1 或 生成一个四次不可约多项式")
        self.input_edit.setAcceptRichText(False)
        mono = QFont("Cascadia Mono", 11)
        if not mono.exactMatch():
            mono = QFont("Consolas", 11)
        self.input_edit.setFont(mono)
        self.input_edit.setMinimumHeight(90)
        self.input_edit.setMaximumHeight(130)
        self.input_edit.setViewportMargins(0, 0, 0, 34)
        layout.addWidget(self.input_edit)

        self.btn_compute = QPushButton("运行分析")
        self.btn_compute.setObjectName("btnPrimary")
        self.btn_compute.clicked.connect(self.perform_calculation)
        self.btn_compute.setParent(self.input_edit)
        self.btn_compute.raise_()

        latex_cap = QLabel("识别到的函数")
        latex_cap.setObjectName("cap")
        layout.addWidget(latex_cap)

        self.latex_label = ClickableLatexLabel(self)
        self.latex_label.setObjectName("latex")
        self.latex_label.setAlignment(Qt.AlignCenter)
        self.latex_label.setMinimumHeight(72)
        self.latex_label.setMaximumHeight(120)
        self.latex_label.setText("等待输入…")
        self.latex_box = QFrame()
        self.latex_box.setObjectName("overlayBox")
        latex_box_layout = QVBoxLayout(self.latex_box)
        latex_box_layout.setContentsMargins(0, 0, 0, 0)
        latex_box_layout.setSpacing(0)
        latex_box_layout.addWidget(self.latex_label)
        layout.addWidget(self.latex_box)
        self.btn_copy_latex = QPushButton("复制 LaTeX", self.latex_box)
        self.btn_copy_latex.setObjectName("btnGhost")
        self.btn_copy_latex.setFixedSize(88, 26)
        self.btn_copy_latex.clicked.connect(self.copy_latex_code)
        self.btn_copy_latex.raise_()

        plot_cap = QLabel("函数图像")
        plot_cap.setObjectName("cap")
        layout.addWidget(plot_cap)
        self.plot_label = QLabel()
        self.plot_label.setObjectName("plot")
        self.plot_label.setAlignment(Qt.AlignCenter)
        self.plot_label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        layout.addWidget(self.plot_label, 1)
        return panel

    def _build_right_panel(self) -> QWidget:
        panel = QFrame()
        panel.setObjectName("panel")
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        self.irred_label = self._metric_block("不可约性结论")
        self.bounds_label = self._metric_block("根区间估计")
        layout.addWidget(self.irred_label)
        layout.addWidget(self.bounds_label)

        roots_cap = QLabel("全部实根")
        roots_cap.setObjectName("cap")
        layout.addWidget(roots_cap)
        self.roots_browser = QTextBrowser()
        self.roots_browser.setObjectName("roots")
        self.roots_browser.setMinimumHeight(120)
        self.roots_browser.setMaximumHeight(180)
        self.roots_box = QFrame()
        self.roots_box.setObjectName("overlayBox")
        roots_box_layout = QVBoxLayout(self.roots_box)
        roots_box_layout.setContentsMargins(0, 0, 0, 0)
        roots_box_layout.setSpacing(0)
        self.roots_browser.setViewportMargins(0, 30, 0, 0)
        roots_box_layout.addWidget(self.roots_browser)
        layout.addWidget(self.roots_box, 0)
        self.btn_copy_roots = QPushButton("复制", self.roots_box)
        self.btn_copy_roots.setObjectName("btnGhost")
        self.btn_copy_roots.setFixedSize(56, 26)
        self.btn_copy_roots.clicked.connect(self.copy_roots_text)
        self.btn_export_roots = QPushButton("下载 xlsx", self.roots_box)
        self.btn_export_roots.setObjectName("btnGhost")
        self.btn_export_roots.setFixedSize(88, 26)
        self.btn_export_roots.clicked.connect(self.export_roots_xlsx)
        self.btn_copy_roots.raise_()
        self.btn_export_roots.raise_()
        layout.addStretch(1)
        return panel

    def _metric_block(self, title: str) -> QFrame:
        block = QFrame()
        block.setObjectName("metric")
        lay = QVBoxLayout(block)
        lay.setContentsMargins(12, 10, 12, 10)
        cap = QLabel(title)
        cap.setObjectName("metricCap")
        val = QLabel("—")
        val.setObjectName("metricVal")
        val.setWordWrap(True)
        lay.addWidget(cap)
        lay.addWidget(val)
        block.value_label = val
        return block

    def _apply_theme(self):
        self.setStyleSheet(
            """
            QWidget#RootWindow { background: #f3f6fb; color: #1f2937; font-size: 13px; }
            QFrame#hero { background: #ffffff; border: 1px solid #dbe4f0; border-radius: 12px; }
            QLabel#title { font-size: 21px; font-weight: 700; color: #0f172a; }
            QLabel#subtitle { color: #5b6b84; }
            QProgressBar#statusBar {
                background: #f2f6fd;
                border: 1px solid #cfdcf1;
                border-radius: 10px;
                color: #2f4466;
                padding: 1px;
                min-height: 20px;
                text-align: center;
                font-weight: 600;
            }
            QProgressBar#statusBar::chunk {
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:0,
                    stop:0 #7dd3fc, stop:0.55 #4f9cf7, stop:1 #2563eb
                );
                border-radius: 8px;
            }
            QFrame#panel { background: #ffffff; border: 1px solid #dbe4f0; border-radius: 12px; }
            QLabel#cap { color: #51627e; font-weight: 700; font-size: 11px; letter-spacing: 0.4px; }
            QPushButton#btnPrimary {
                background: #2563eb; color: #fff; border: none; border-radius: 8px; padding: 10px 20px; font-weight: 600;
            }
            QPushButton#btnPrimary:hover { background: #1d4ed8; }
            QPushButton#btnPrimary:disabled { background: #93c5fd; color: #eff6ff; }
            QPushButton#btnGhost { background: #ffffff; border: 1px solid #cfd9e8; border-radius: 8px; color: #334155; padding: 8px 16px; }
            QPushButton#btnGhost:hover { background: #f8fbff; }
            QTextEdit, QTextBrowser#roots { background: #f8fbff; border: 1px solid #d6e0ef; border-radius: 8px; padding: 10px; color: #1e293b; }
            QTextEdit:focus { border: 1px solid #2563eb; }
            QLabel#latex { background: #f8fbff; border: 1px solid #d6e0ef; border-radius: 8px; padding: 8px; color: #64748b; }
            QLabel#plot { background: #f8fbff; border: 1px solid #d6e0ef; border-radius: 8px; padding: 1px; margin: 0px; }
            QFrame#metric { background: #f9fbff; border: 1px solid #d6e0ef; border-radius: 8px; }
            QLabel#metricCap { color: #64748b; font-size: 11px; font-weight: 700; }
            QLabel#metricVal { color: #0f172a; font-size: 13px; }
        """
        )
        # 输入框内按钮样式
        self.btn_compute.setStyleSheet(
            "QPushButton {"
            "background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #3b82f6, stop:1 #2563eb);"
            "color: #fff; border: 1px solid #1d4ed8; border-radius: 9px;"
            "padding: 7px 14px; font-weight: 700; letter-spacing: 0.3px;"
            "}"
            "QPushButton:hover {"
            "background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #60a5fa, stop:1 #3b82f6);"
            "}"
            "QPushButton:pressed {"
            "background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #2563eb, stop:1 #1d4ed8);"
            "}"
            "QPushButton:disabled {"
            "background: #bfdbfe; border: 1px solid #93c5fd; color: #eff6ff;"
            "}"
        )
        ghost_compact = (
            "QPushButton {"
            "background: #ffffff; border: 1px solid #cfd9e8; border-radius: 6px; color: #334155;"
            "padding: 4px 10px; font-size: 11px;"
            "}"
            "QPushButton:hover { background: #f8fbff; }"
        )
        self.btn_copy_latex.setStyleSheet(ghost_compact)
        self.btn_copy_roots.setStyleSheet(ghost_compact)
        self.btn_export_roots.setStyleSheet(ghost_compact)
        self.btn_docs.setStyleSheet(
            "QPushButton {"
            "background: #f5f7fb; border: 1px solid #d5dceb; color: #5b667a;"
            "border-radius: 8px; padding: 8px 16px; font-weight: 500;"
            "}"
            "QPushButton:hover { background: #eef3fa; color: #475569; }"
            "QPushButton:pressed { background: #e7edf7; }"
        )

    @property
    def api_key(self) -> str:
        return self.config.api_key

    def open_principle_pdf(self):
        QDesktopServices.openUrl(QUrl(self.config.docs_url))

    def _device_pixel_ratio(self) -> float:
        handle = self.windowHandle()
        if handle:
            return max(1.0, float(handle.devicePixelRatio()))
        screen = QApplication.primaryScreen()
        if screen:
            return max(1.0, float(screen.devicePixelRatio()))
        return 1.0

    def perform_calculation(self):
        text = self.input_edit.toPlainText().strip()
        if not text:
            self.latex_label.setText("请输入数学表达式")
            self.status_bar.setFormat("请输入表达式后再运行")
            return
        if not self.api_key:
            self.latex_label.setText("错误：未配置 DeepSeek API Key")
            self.irred_label.value_label.setText("请设置 DEEPSEEK_API_KEY")
            self.status_bar.setFormat("API Key 未配置")
            return
        self.btn_compute.setEnabled(False)
        self.btn_compute.setText("分析中...")
        self._start_progress()
        self.roots_browser.setHtml("")
        self.plot_label.clear()
        self.start_async_calculation(text, self.api_key)

    def start_async_calculation(self, input_text: str, api_key: str):
        self.cleanup_thread()

        self.thread = QThread(self)
        self.worker = CalculationWorker()
        self.worker.moveToThread(self.thread)

        self.worker.finished.connect(self.on_finished, Qt.QueuedConnection)
        self.worker.error.connect(self.on_error, Qt.QueuedConnection)
        self.request_calculation.connect(self.worker.process, Qt.QueuedConnection)

        self.thread.start()
        self.request_calculation.emit(input_text, api_key)

    def render_latex_to_pixmap(self, latex_str: str, target_size: QSize) -> QPixmap:
        try:
            width = max(260, target_size.width())
            height = max(84, target_size.height())
            dpr = self._device_pixel_ratio()
            base_dpi = 120
            dpi = int(base_dpi * dpr * 2)

            fig, ax = plt.subplots(figsize=(width / base_dpi, height / base_dpi), dpi=dpi)
            ax.text(0.5, 0.5, f"$f(x) = {latex_str}$", fontsize=22, ha="center", va="center", usetex=False)
            ax.axis("off")
            ax.set_xlim(0, 1)
            ax.set_ylim(0, 1)

            from io import BytesIO

            buf = BytesIO()
            fig.savefig(buf, format="png", bbox_inches="tight", pad_inches=0.2, transparent=True, dpi=dpi)
            buf.seek(0)

            pixmap = QPixmap()
            pixmap.loadFromData(buf.getvalue())
            pixmap.setDevicePixelRatio(dpr)
            pixmap = pixmap.scaled(width, height, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            plt.close(fig)
            return pixmap
        except Exception:
            return None

    def on_finished(self, result):
        self.last_result = result
        poly_latex = latex(result["poly"].as_expr())
        self.latex_label.set_latex(poly_latex)
        self.irred_label.value_label.setText(result["irreducibility"])
        self.bounds_label.value_label.setText(f"[{result['left_bound']:.6f}, {result['right_bound']:.6f}]")

        roots = result["roots"]
        if roots:
            root_str = "<br>".join([f"x{i+1} = {r:.8f}" for i, r in enumerate(roots)])
        else:
            root_str = "无实根"
        self.roots_browser.setHtml(root_str)
        self._finish_progress(success=True)
        self.btn_compute.setEnabled(True)
        self.btn_compute.setText("运行分析")

        self.cleanup_thread()
        QTimer.singleShot(0, self._refresh_after_layout)

    def on_error(self, error_msg):
        self.last_result = None
        self.latex_label.clear()
        self.latex_label.setText("处理失败")
        self.latex_label.set_latex("")
        self.irred_label.value_label.setText(error_msg)
        self.bounds_label.value_label.setText("—")
        self.roots_browser.setPlainText("")
        self.plot_label.clear()
        self._finish_progress(success=False)
        self.btn_compute.setEnabled(True)
        self.btn_compute.setText("运行分析")
        self.cleanup_thread()

    def _start_progress(self):
        self._progress_value = 8
        self.status_bar.setValue(self._progress_value)
        self.status_bar.setFormat("正在分析...")
        self.status_bar.setStyleSheet(
            "QProgressBar#statusBar {"
            "background: #f2f6fd; border: 1px solid #cfdcf1; border-radius: 10px;"
            "color: #2f4466; padding: 1px; min-height: 20px; text-align: center; font-weight: 600;"
            "}"
            "QProgressBar#statusBar::chunk {"
            "background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #7dd3fc, stop:0.55 #4f9cf7, stop:1 #2563eb);"
            "border-radius: 8px;"
            "}"
        )
        if not self._progress_timer.isActive():
            self._progress_timer.start()

    def _advance_progress(self):
        # 计算中最多推进到 92%，保留完成态空间，视觉更平滑。
        if self._progress_value < 60:
            step = 2
        else:
            step = 1
        self._progress_value = min(92, self._progress_value + step)
        self.status_bar.setValue(self._progress_value)

    def _finish_progress(self, success: bool):
        self._progress_timer.stop()
        if success:
            self._progress_value = 100
            self.status_bar.setValue(self._progress_value)
            self.status_bar.setFormat("分析完成")
            self.status_bar.setStyleSheet(
                "QProgressBar#statusBar {"
                "background: #f0fdf4; border: 1px solid #a7f3d0; border-radius: 10px;"
                "color: #14532d; padding: 1px; min-height: 20px; text-align: center; font-weight: 700;"
                "}"
                "QProgressBar#statusBar::chunk {"
                "background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #4ade80, stop:1 #22c55e);"
                "border-radius: 8px;"
                "}"
            )
        else:
            self._progress_value = 0
            self.status_bar.setValue(self._progress_value)
            self.status_bar.setFormat("分析失败，请检查输入与网络后重试")
            self.status_bar.setStyleSheet(
                "QProgressBar#statusBar {"
                "background: #fff1f2; border: 1px solid #fecdd3; border-radius: 10px;"
                "color: #881337; padding: 1px; min-height: 20px; text-align: center; font-weight: 700;"
                "}"
                "QProgressBar#statusBar::chunk {"
                "background: #fb7185; border-radius: 8px;"
                "}"
            )

    def _set_progress_ready_style(self):
        self.status_bar.setValue(0)
        self.status_bar.setFormat("就绪")
        self.status_bar.setStyleSheet(
            "QProgressBar#statusBar {"
            "background: #f0fdf4; border: 1px solid #a7f3d0; border-radius: 10px;"
            "color: #14532d; padding: 1px; min-height: 20px; text-align: center; font-weight: 700;"
            "}"
            "QProgressBar#statusBar::chunk {"
            "background: #4ade80; border-radius: 8px;"
            "}"
        )

    def copy_roots_text(self):
        if not self.last_result:
            self.status_bar.setFormat("暂无可复制的实根")
            return
        roots = self.last_result.get("roots", [])
        text = "\n".join([f"{r:.8f}" for r in roots]) if roots else "无实根"
        QApplication.clipboard().setText(text)
        self._flash_button_success(self.btn_copy_roots, "复制")

    def export_roots_xlsx(self):
        if not self.last_result:
            self.status_bar.setFormat("暂无可导出的实根")
            return

        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "导出实根",
            "roots.xlsx",
            "Excel Files (*.xlsx)",
        )
        if not file_path:
            return
        if not file_path.lower().endswith(".xlsx"):
            file_path += ".xlsx"

        roots = self.last_result.get("roots", [])
        self._write_roots_xlsx(file_path, roots)
        self._flash_button_success(self.btn_export_roots, "下载 xlsx")

    def copy_latex_code(self):
        latex_code = self.latex_label.latex_str if hasattr(self.latex_label, "latex_str") else ""
        if not latex_code:
            self.status_bar.setFormat("暂无可复制的 LaTeX")
            return
        QApplication.clipboard().setText(latex_code)
        self._flash_button_success(self.btn_copy_latex, "复制 LaTeX")

    def _flash_button_success(self, button: QPushButton, original_text: str):
        button.setText("✓")
        QTimer.singleShot(1200, lambda: button.setText(original_text))

    def _write_roots_xlsx(self, file_path: str, roots: List[float]):
        rows = [("index", "root")]
        if roots:
            rows.extend([(str(i), f"{r:.8f}") for i, r in enumerate(roots, start=1)])
        else:
            rows.append(("1", "无实根"))

        def esc(text: str) -> str:
            return (
                text.replace("&", "&amp;")
                .replace("<", "&lt;")
                .replace(">", "&gt;")
                .replace('"', "&quot;")
                .replace("'", "&apos;")
            )

        sheet_rows = []
        for r_idx, (c1, c2) in enumerate(rows, start=1):
            sheet_rows.append(
                f'<row r="{r_idx}">'
                f'<c r="A{r_idx}" t="inlineStr"><is><t>{esc(c1)}</t></is></c>'
                f'<c r="B{r_idx}" t="inlineStr"><is><t>{esc(c2)}</t></is></c>'
                f"</row>"
            )

        sheet_xml = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
            "<sheetData>"
            + "".join(sheet_rows)
            + "</sheetData></worksheet>"
        )

        content_types = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="xml" ContentType="application/xml"/>
<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>
<Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>
</Types>"""

        rels = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>
</Relationships>"""

        workbook = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
<sheets><sheet name="roots" sheetId="1" r:id="rId1"/></sheets>
</workbook>"""

        workbook_rels = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>
</Relationships>"""

        with zipfile.ZipFile(file_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            zf.writestr("[Content_Types].xml", content_types)
            zf.writestr("_rels/.rels", rels)
            zf.writestr("xl/workbook.xml", workbook)
            zf.writestr("xl/_rels/workbook.xml.rels", workbook_rels)
            zf.writestr("xl/worksheets/sheet1.xml", sheet_xml)

    def cleanup_thread(self):
        if self.thread:
            try:
                self.request_calculation.disconnect(self.worker.process)
            except Exception:
                pass
            self.thread.quit()
            self.thread.wait()
            self.thread = None
            self.worker = None

    def draw_plot(self, poly: Poly, left: float, right: float, roots: List[float]):
        from io import BytesIO

        import numpy as np
        from matplotlib.figure import Figure
        from matplotlib.ticker import ScalarFormatter

        display_width, display_height = self._plot_pixel_size()
        # 预留边框安全区，避免左/下边缘被控件边框覆盖。
        target_width = max(1, display_width - 2)
        # 底部额外预留，避免在不同缩放比例下出现 1~2px 截断。
        target_height = max(1, display_height - 4)
        dpr = self._device_pixel_ratio()
        scale_factor = max(2.0, dpr * 1.5)
        base_dpi = 100
        high_dpi = base_dpi * scale_factor

        fig = Figure(figsize=(target_width / base_dpi, target_height / base_dpi), dpi=high_dpi)
        ax = fig.add_subplot(111)

        x_vals = np.linspace(left, right, 1000)
        y_vals = np.array([float(poly.eval(float(xv))) for xv in x_vals])

        ax.plot(x_vals, y_vals, color="#2563eb", linewidth=max(1.0, min(2.4, 1.0 + 0.45 * dpr)), antialiased=True)
        for r in roots:
            if left <= r <= right:
                ax.plot(r, float(poly.eval(r)), "o", color="#dc2626", markersize=max(4.0, min(9.0, 3.2 + dpr)), zorder=5)

        # 给绘制内容留出安全边距，避免图像内容本身被边界裁切。
        x_span = max(1e-9, right - left)
        y_min = float(np.min(y_vals))
        y_max = float(np.max(y_vals))
        y_span = max(1e-9, y_max - y_min)
        ax.set_xlim(left - x_span * 0.02, right + x_span * 0.02)
        ax.set_ylim(y_min - y_span * 0.1, y_max + y_span * 0.06)

        ax.axhline(0, color="#475569", linewidth=max(0.5, min(1.1, 0.45 + 0.2 * dpr)))
        ax.axvline(0, color="#475569", linewidth=max(0.5, min(1.1, 0.45 + 0.2 * dpr)))
        ax.grid(True, linestyle="--", alpha=0.45, linewidth=max(0.45, min(1.0, 0.35 + 0.18 * dpr)))
        # 给坐标数字更充足显示空间，避免左侧/底部数字裁切。
        fig.subplots_adjust(left=0.11, right=0.992, bottom=0.12, top=0.99)

        # 强制使用稳定的数字格式，减少“看起来全是0”的误判。
        formatter = ScalarFormatter(useMathText=False)
        formatter.set_scientific(False)
        formatter.set_useOffset(False)
        ax.xaxis.set_major_formatter(formatter)
        ax.yaxis.set_major_formatter(formatter)
        ax.tick_params(axis="both", labelsize=9)

        buf = BytesIO()
        fig.savefig(buf, format="png", dpi=high_dpi, facecolor="white", edgecolor="none", backend="Agg")
        buf.seek(0)
        pixmap = QPixmap()
        pixmap.loadFromData(buf.getvalue())
        # 不设置 DPR，避免在部分高分屏下出现底部 1 像素截断。
        self.plot_label.setPixmap(
            pixmap.scaled(target_width, target_height, Qt.IgnoreAspectRatio, Qt.SmoothTransformation)
        )
        plt.close(fig)
        buf.close()

    def _plot_pixel_size(self) -> Tuple[int, int]:
        w = self.plot_label.width()
        h = self.plot_label.height()
        if w < 64:
            w = max(480, self.width() - 80)
        if h < 64:
            h = max(260, int(self.height() * 0.35))
        return w, h

    def _refresh_latex_display(self, poly_latex: str, expr_fallback: str):
        tw, th = self.latex_label.width(), self.latex_label.height()
        if tw < 32 or th < 32:
            tw, th = max(400, self.width() // 2), 120
        latex_pixmap = self.render_latex_to_pixmap(poly_latex, QSize(int(tw), int(th)))
        if latex_pixmap and not latex_pixmap.isNull():
            self.latex_label.clear()
            self.latex_label.setPixmap(latex_pixmap)
        else:
            self.latex_label.setText(f"f(x) = {expr_fallback}")

    def _refresh_after_layout(self):
        if not self.last_result:
            return
        poly_latex = latex(self.last_result["poly"].as_expr())
        self._refresh_latex_display(poly_latex, self.last_result["expr"])
        self.draw_plot(
            self.last_result["poly"],
            self.last_result["left_bound"],
            self.last_result["right_bound"],
            self.last_result["roots"],
        )

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._position_input_button()
        self._position_overlay_buttons()
        if self.last_result:
            self._resize_debounce.start()

    def showEvent(self, event):
        super().showEvent(event)
        # 首次显示时再次强制定位，保证按钮出现在右上角。
        self._position_input_button()
        self._position_overlay_buttons()

    def _position_input_button(self):
        # 将“开始分析”按钮固定在输入框内部右下角
        margin = 8
        btn_size = self.btn_compute.sizeHint()
        x = max(margin, self.input_edit.width() - btn_size.width() - margin)
        y = max(margin, self.input_edit.height() - btn_size.height() - margin)
        self.btn_compute.move(x, y)

    def _position_overlay_buttons(self):
        margin_x = 24
        margin_y = 8
        gap = 12
        # LaTeX 区右上角
        latex_btn_size = self.btn_copy_latex.sizeHint()
        self.btn_copy_latex.move(
            max(margin_x, self.latex_box.width() - latex_btn_size.width() - margin_x - 1),
            margin_y,
        )
        self.btn_copy_latex.show()
        self.btn_copy_latex.raise_()
        # 实根区右上角（从右到左：下载、复制）
        export_size = self.btn_export_roots.sizeHint()
        copy_size = self.btn_copy_roots.sizeHint()
        right_edge = self.roots_box.width() - margin_x - 1
        x_export = max(margin_x, right_edge - export_size.width())
        self.btn_export_roots.move(x_export, margin_y)
        x_copy = max(margin_x, x_export - gap - copy_size.width())
        self.btn_copy_roots.move(x_copy, margin_y)
        self.btn_export_roots.show()
        self.btn_copy_roots.show()
        self.btn_export_roots.raise_()
        self.btn_copy_roots.raise_()

