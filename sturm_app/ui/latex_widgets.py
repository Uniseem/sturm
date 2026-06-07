from PySide6.QtCore import Qt
from PySide6.QtGui import QMouseEvent, QPixmap
from PySide6.QtWidgets import QDialog, QLabel, QVBoxLayout

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


from sturm_app.ui.theme import build_dialog_stylesheet


class LatexZoomDialog(QDialog):
    def __init__(self, latex_str: str, parent=None):
        super().__init__(parent)
        self.setWindowTitle("公式详情")
        self.setMinimumSize(640, 300)
        self.setStyleSheet(build_dialog_stylesheet())
        self._latex_str = latex_str

        layout = QVBoxLayout(self)
        self.label = QLabel(self)
        self.label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.label)
        self.render_latex(latex_str)

    def render_latex(self, latex_str: str):
        try:
            scale_factor = 2
            high_dpi = 150 * scale_factor

            fig, ax = plt.subplots(figsize=(8 * scale_factor, 3 * scale_factor), dpi=high_dpi)
            ax.text(
                0.5,
                0.5,
                f"$f(x) = {latex_str}$",
                fontsize=24 * scale_factor,
                ha="center",
                va="center",
                usetex=False,
            )
            ax.axis("off")
            ax.set_xlim(0, 1)
            ax.set_ylim(0, 1)

            from io import BytesIO

            buf = BytesIO()
            fig.savefig(buf, format="png", bbox_inches="tight", pad_inches=0.3, transparent=True, dpi=high_dpi)
            buf.seek(0)

            pixmap = QPixmap()
            pixmap.loadFromData(buf.getvalue())
            if self.label.width() > 0 and self.label.height() > 0:
                pixmap = pixmap.scaled(
                    self.label.width() - 8,
                    self.label.height() - 8,
                    Qt.KeepAspectRatio,
                    Qt.SmoothTransformation,
                )
            self.label.setPixmap(pixmap)
            plt.close(fig)
        except Exception as e:
            self.label.setText(f"渲染失败: {e}")

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self._latex_str:
            self.render_latex(self._latex_str)


class ClickableLatexLabel(QLabel):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.latex_str = ""
        self.setCursor(Qt.PointingHandCursor)
        self.setToolTip("点击放大查看")

    def set_latex(self, latex_str: str):
        self.latex_str = latex_str

    def mousePressEvent(self, event: QMouseEvent):
        if event.button() == Qt.LeftButton and self.latex_str:
            LatexZoomDialog(self.latex_str, self).exec()
        super().mousePressEvent(event)

