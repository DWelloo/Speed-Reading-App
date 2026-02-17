from PyQt6.QtCore import QObject, pyqtSignal, QTimer
from file_ingestion import ingest_file

class PlayerViewModel(QObject):
    wordChanged = pyqtSignal(str)
    speedChanged = pyqtSignal(int)
    playingChanged = pyqtSignal(bool)
    # buttonsClicked = pyqtSignal(bool)

    def __init__(self):
        super().__init__()
        self._words_per_minute = 100
        self._speed_ms = 60000 / self._words_per_minute
        self._playing = False
        self._words = []
        self._i = 0

        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)

    def set_speed(self, words_per_minute: int):
        self._words_per_minute = words_per_minute
        self._speed_ms = 60000 / self._words_per_minute
        self.speedChanged.emit(self._words_per_minute)
        if self._playing:
            self._timer.start(self._speed_ms)

    def load_text(self):
        data = ingest_file()
        # print(data.iloc[0, 0])
        if data is not None:
            # self._words = [word.strip(".,/-_+-=!@#$%^&*;:'\"<>?/\\|`~") for word in str(data.iloc[0, 0]).split()]
            self._words = [word for word in str(data.iloc[0, 0]).split()]
            print(self._words)
        self.reset()

    def play(self):
        if self._playing:
            return
        self._playing = True
        self.playingChanged.emit(True)
        self._timer.start(self._speed_ms)

    def pause(self):
        if not self._playing:
            return
        self._playing = False
        self.playingChanged.emit(False)
        self._timer.stop()

    def reset(self):
        self._timer.stop()
        self._playing = False
        self.playingChanged.emit(False)
        self._i = 0
        self.wordChanged.emit(self._words[0] if self._words else "")
        # self.buttonsClicked.emit(False)

    def _tick(self):
        if not self._words:
            self.pause()
            self.wordChanged.emit("")
            return

        self._i += 1
        if self._i >= len(self._words):
            self.pause()
            return
        self.wordChanged.emit(self._words[self._i])

    def fast_forward(self):
        if not self._words:
            return
        self._i = min(self._i + self._words_per_minute//60, len(self._words) - 1)
        self.wordChanged.emit(self._words[self._i])

    def fast_rewind(self):
        if not self._words:
            return
        self._i = max(self._i - self._words_per_minute//60, 0)
        self.wordChanged.emit(self._words[self._i])
