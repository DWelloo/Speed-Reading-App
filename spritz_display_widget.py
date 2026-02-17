from PyQt6.QtWidgets import QApplication, QWidget, QVBoxLayout, QPushButton
from PyQt6.QtGui import QPainter, QPen, QColor, QFont, QFontMetrics
from PyQt6.QtCore import Qt, QRect, QTimer


def default_orp_index(word: str) -> int:
    """
    Popularna heurystyka ORP (zbliżona do Spritz):
    1-5 -> 1, 6-9 -> 2, 10-13 -> 3, 14+ -> 4 (0-based)
    """
    n = len(word)
    if n <= 1:
        return 0
    if n <= 5:
        return 1
    if n <= 9:
        return 2
    if n <= 13:
        return 3
    return 4


class SpritzDisplay(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("spritzPanel")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setAutoFillBackground(False)
        self._word = "Hello!"
        self._orp = default_orp_index(self._word)

        self._font = QFont("Segoe UI", 32)
        self._pivot_color = QColor("#ff3b30")  # czerwony
        self._text_color = QColor("#111111")
        self._frame_color = QColor("#cfd4d6")
        self._guide_color = QColor("#7a7a7a")
        self._rect_color = QColor("#f4f5f6")

        self.setMinimumHeight(140)

    def setWord(self, word, orp_index = None):
        self._word = word or ""
        self._orp = default_orp_index(self._word) if orp_index is None else max(0, min(orp_index, len(self._word) - 1))
        self.update()

    def setColors(self, text = None, pivot = None, rect_color = None):
        if text is not None:
            self._text_color = text
        if pivot is not None:
            self._pivot_color = pivot
        if rect_color is not None:
            self._rect_color = rect_color
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing, True)

        r = self.rect()

        # "panel" jak na Spritz: jasne tło + ramka
        panel = r.adjusted(20, 20, -20, -20)
        p.fillRect(panel, self._rect_color) # trzeba to zmieniać
        # p.fillRect(panel, QColor("#111111"))
        p.setPen(QPen(self._frame_color, 2))
        p.drawRoundedRect(panel, 10, 10)

        # linia prowadząca u góry + małe znaczniki góra/dół w środku
        guide_y = panel.top() + 18
        p.setPen(QPen(self._guide_color, 2))
        # p.drawLine(panel.left() + 18, guide_y, panel.right() - 18, guide_y)

        pivot_x = panel.center().x()
        # p.drawLine(pivot_x, guide_y, pivot_x, guide_y + 10)                 # górny znaczek
        # p.drawLine(pivot_x, panel.bottom() - 18, pivot_x, panel.bottom() - 28)  # dolny znaczek

        #########################################################################
        fm = QFontMetrics(self._font)
        text_y = panel.center().y() + (fm.ascent() - fm.descent()) // 2
        
        text_top = text_y - fm.ascent()
        text_bottom = text_y + fm.descent()

        marker_gap = 6
        marker_len = 10

        # górny
        top_marker_bottom = text_top - marker_gap
        top_marker_top = top_marker_bottom - marker_len
        p.drawLine(pivot_x, top_marker_top, pivot_x, top_marker_bottom)

        # dolny
        bottom_marker_top = text_bottom + marker_gap
        bottom_marker_bottom = bottom_marker_top + marker_len
        p.drawLine(pivot_x, bottom_marker_top, pivot_x, bottom_marker_bottom)
        #########################################################################

        # przygotuj font i metryki
        p.setFont(self._font)
        fm = QFontMetrics(self._font)

        word = self._word
        if not word:
            return

        orp = max(0, min(self._orp, len(word) - 1))
        left = word[:orp]
        pivot = word[orp]
        right = word[orp + 1 :]

        # Pozycjonowanie: chcemy, żeby *pivot* był zawsze na pivot_x.
        left_w = fm.horizontalAdvance(left)
        pivot_w = fm.horizontalAdvance(pivot)

        # baseline (tak, żeby było "na środku" panelu)
        text_y = panel.center().y() + fm.ascent() // 2

        # x tak, by pivot startował na (pivot_x - połowa pivot_w), a jego środek był na pivot_x
        pivot_start_x = pivot_x - pivot_w // 2
        left_start_x = pivot_start_x - left_w
        right_start_x = pivot_start_x + pivot_w

        # rysuj lewą część, pivot (czerwony), prawą część
        p.setPen(self._text_color)
        p.drawText(left_start_x, text_y, left)

        p.setPen(self._pivot_color)
        p.drawText(pivot_start_x, text_y, pivot)

        p.setPen(self._text_color)
        p.drawText(right_start_x, text_y, right)


# ---- DEMO ----
class Demo(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Spritz display demo")

        self.display = SpritzDisplay()
        self.btn = QPushButton("Start demo")

        layout = QVBoxLayout(self)
        layout.addWidget(self.display)
        layout.addWidget(self.btn)

        self.words = "Otis Skryba Jak to jest być skrybą dobrze".split()
        self.i = 0

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.next_word)

        self.btn.clicked.connect(self.toggle)

    def toggle(self):
        if self.timer.isActive():
            self.timer.stop()
            self.btn.setText("Start demo")
        else:
            self.timer.start(250)  # ms / słowo
            self.btn.setText("Stop")

    def next_word(self):
        self.display.setWord(self.words[self.i])
        self.i = (self.i + 1) % len(self.words)


if __name__ == "__main__":
    import sys
    app = QApplication(sys.argv)
    w = Demo()
    w.resize(700, 220)
    w.show()
    sys.exit(app.exec())
