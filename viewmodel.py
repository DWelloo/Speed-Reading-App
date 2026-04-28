from PyQt6.QtCore import QObject, pyqtSignal, QTimer, QThread
from file_ingestion import ingest_file
from google import genai
from google.genai import types
import json
from utils import API_key

class PlayerViewModel(QObject):
    wordChanged = pyqtSignal(str)
    speedChanged = pyqtSignal(int)
    playingChanged = pyqtSignal(bool)
    quizReady = pyqtSignal(list)
    quizError = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self._words_per_minute = 100
        self._speed_ms = 60000 / self._words_per_minute
        self._playing = False
        self._words = []
        self._i = 0
        self._api_key = API_key
        self._client = genai.Client(api_key=self._api_key)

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
            # print(self._words)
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

    def generate_quiz(self):
        """Generuje quiz na podstawie self._words i zapisuje do self.current_quiz"""
        
        if isinstance(self._words, list):
            full_text = " ".join(self._words)
        else:
            full_text = self._words

        prompt = f"""Jesteś ekspertem od czytania ze zrozumieniem. Przeczytaj poniższy tekst i wygeneruj test wyboru składający się z DOKŁADNIE 10 pytań.
Zasady:
1. Pytania sprawdzają zrozumienie faktów i kontekstu.
2. 4 opcje odpowiedzi, tylko 1 poprawna.
3. Zwróć wynik WYŁĄCZNIE w formacie JSON z kluczem "quiz" zawierającym tablicę obiektów.
Każdy obiekt ma mieć klucze: "question" (string), "options" (tablica 4 stringów), "correct_index" (liczba 0-3).

TEKST DO ANALIZY:
{full_text}"""

        self.is_loading = True

        try:
            # return
            response = self._client.models.generate_content(
                model='gemini-3-flash-preview',
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    temperature=0.2, 
                )
            )

            quiz_data = json.loads(response.text)
            self.current_quiz = quiz_data.get("quiz", [])
            
            return self.current_quiz

        except Exception as e:
            print(f"Wystąpił błąd podczas generowania quizu: {e}")
            return None
            
        finally:
            self.is_loading = False

    def generate_quiz_async(self):
        """Runs generate_quiz in a background thread and emits quizReady/quizError when done."""
        self._quiz_thread = _QuizWorker(self)
        self._quiz_thread.finished.connect(self.quizReady)
        self._quiz_thread.error.connect(self.quizError)
        self._quiz_thread.start()


class _QuizWorker(QThread):
    finished = pyqtSignal(list)
    error = pyqtSignal(str)

    def __init__(self, vm: "PlayerViewModel"):
        super().__init__()
        self._vm = vm

    def run(self):
        try:
            result = self._vm.generate_quiz()
            if result is not None:
                self.finished.emit(result)
            else:
                self.error.emit("Nie udało się wygenerować quizu.")
        except Exception as e:
            self.error.emit(str(e))

if __name__ == "__main__":
    from PyQt6.QtWidgets import QApplication 
    import sys
    app = QApplication(sys.argv)
    vm = PlayerViewModel()
    vm.load_text()
    vm.generate_quiz()
    print(vm.current_quiz)

