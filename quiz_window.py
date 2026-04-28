from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QStackedWidget, QSizePolicy, QFrame
)
from PyQt6.QtCore import Qt, QPropertyAnimation, QEasingCurve, pyqtProperty
from PyQt6.QtGui import QFont, QColor, QPalette


ANSWER_COLORS = ["#d90c9b", "#3498db", "#8fd917", "#f39c12"]
ANSWER_HOVER_COLORS = ["#cb0b91", "#2980b9", "#7cbd14", "#d68910"]
ANSWER_LABELS = ["A", "B", "C", "D"]


class QuizWindow(QWidget):
    def __init__(self, vm, parent=None):
        super().__init__(parent)
        self.vm = vm
        self.setWindowTitle("Evaluation Quiz")
        self.resize(700, 500)
        self.setWindowFlags(Qt.WindowType.Window)

        self._questions = []
        self._current = 0
        self._score = 0

        self._stack = QStackedWidget(self)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self._stack)

        self._loading_page = self._build_loading_page()
        self._quiz_page = self._build_quiz_page()
        self._result_page = self._build_result_page()

        self._stack.addWidget(self._loading_page)   # index 0
        self._stack.addWidget(self._quiz_page)       # index 1
        self._stack.addWidget(self._result_page)     # index 2

        self._stack.setCurrentIndex(0)

        self.vm.quizReady.connect(self._on_quiz_ready)
        self.vm.quizError.connect(self._on_quiz_error)

    # ------------------------------------------------------------------ pages

    def _build_loading_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        spinner = QLabel("⏳")
        spinner.setFont(QFont("Segoe UI", 48))
        spinner.setAlignment(Qt.AlignmentFlag.AlignCenter)

        msg = QLabel("Generating quiz, please wait…")
        msg.setFont(QFont("Segoe UI", 16))
        msg.setAlignment(Qt.AlignmentFlag.AlignCenter)

        layout.addWidget(spinner)
        layout.addSpacing(16)
        layout.addWidget(msg)
        return page

    def _build_quiz_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(32, 24, 32, 24)
        layout.setSpacing(20)

        # progress / counter
        self._progress_label = QLabel("")
        self._progress_label.setFont(QFont("Segoe UI", 11))
        self._progress_label.setAlignment(Qt.AlignmentFlag.AlignRight)

        # question
        self._question_label = QLabel("")
        self._question_label.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        self._question_label.setWordWrap(True)
        self._question_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._question_label.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred
        )

        # answer buttons
        self._answer_buttons: list[QPushButton] = []
        answers_layout = QVBoxLayout()
        answers_layout.setSpacing(10)
        for i in range(4):
            btn = QPushButton()
            btn.setFont(QFont("Segoe UI", 13))
            btn.setMinimumHeight(52)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            color = ANSWER_COLORS[i]
            hover = ANSWER_HOVER_COLORS[i]
            btn.setStyleSheet(
                f"""
                QPushButton {{
                    background-color: {color};
                    color: white;
                    border: none;
                    border-radius: 10px;
                    padding: 8px 16px;
                    text-align: left;
                }}
                QPushButton:hover:enabled {{
                    background-color: {hover};
                }}
                QPushButton:disabled {{
                    opacity: 0.85;
                }}
                """
            )
            btn.clicked.connect(lambda checked, idx=i: self._on_answer_clicked(idx))
            self._answer_buttons.append(btn)
            answers_layout.addWidget(btn)

        # feedback label
        self._feedback_label = QLabel("")
        self._feedback_label.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        self._feedback_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._feedback_label.setMinimumHeight(32)

        # next button
        self._next_btn = QPushButton("Next →")
        self._next_btn.setFont(QFont("Segoe UI", 13))
        self._next_btn.setMinimumHeight(44)
        self._next_btn.setMaximumWidth(200)
        self._next_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._next_btn.setStyleSheet(
            """
            QPushButton {
                background-color: #2c3e50;
                color: white;
                border-radius: 8px;
                padding: 6px 20px;
            }
            QPushButton:hover { background-color: #3d5166; }
            """
        )
        self._next_btn.hide()
        self._next_btn.clicked.connect(self._next_question)

        layout.addWidget(self._progress_label)
        layout.addWidget(self._question_label)
        layout.addStretch(1)
        layout.addLayout(answers_layout)
        layout.addWidget(self._feedback_label)
        layout.addWidget(self._next_btn, alignment=Qt.AlignmentFlag.AlignHCenter)

        return page

    def _build_result_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(20)

        title = QLabel("Quiz Complete!")
        title.setFont(QFont("Segoe UI", 26, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self._score_label = QLabel("")
        self._score_label.setFont(QFont("Segoe UI", 18))
        self._score_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        restart_btn = QPushButton("Retry Quiz")
        restart_btn.setFont(QFont("Segoe UI", 13))
        restart_btn.setMinimumHeight(44)
        restart_btn.setMaximumWidth(200)
        restart_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        restart_btn.setStyleSheet(
            """
            QPushButton {
                background-color: #27ae60;
                color: white;
                border-radius: 8px;
                padding: 6px 20px;
            }
            QPushButton:hover { background-color: #219a52; }
            """
        )
        restart_btn.clicked.connect(self._restart)

        close_btn = QPushButton("Close")
        close_btn.setFont(QFont("Segoe UI", 13))
        close_btn.setMinimumHeight(44)
        close_btn.setMaximumWidth(200)
        close_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        close_btn.setStyleSheet(
            """
            QPushButton {
                background-color: #7f8c8d;
                color: white;
                border-radius: 8px;
                padding: 6px 20px;
            }
            QPushButton:hover { background-color: #636e72; }
            """
        )
        close_btn.clicked.connect(self.close)

        layout.addWidget(title)
        layout.addWidget(self._score_label)
        layout.addSpacing(10)
        layout.addWidget(restart_btn, alignment=Qt.AlignmentFlag.AlignHCenter)
        layout.addWidget(close_btn, alignment=Qt.AlignmentFlag.AlignHCenter)
        return page

    # ------------------------------------------------------------------ slots

    def _on_quiz_ready(self, questions: list):
        self._questions = questions
        self._current = 0
        self._score = 0
        self._show_question()
        self._stack.setCurrentIndex(1)

    def _on_quiz_error(self, message: str):
        self._question_label.setText(f"Error: {message}")
        self._stack.setCurrentIndex(1)

    def _show_question(self):
        q = self._questions[self._current]
        total = len(self._questions)
        self._progress_label.setText(f"Question {self._current + 1} / {total}")
        self._question_label.setText(q["question"])
        self._feedback_label.setText("")
        self._next_btn.hide()

        for i, btn in enumerate(self._answer_buttons):
            option_text = q["options"][i] if i < len(q["options"]) else ""
            btn.setText(f"  {ANSWER_LABELS[i]}.  {option_text}")
            btn.setEnabled(True)
            color = ANSWER_COLORS[i]
            hover = ANSWER_HOVER_COLORS[i]
            btn.setStyleSheet(
                f"""
                QPushButton {{
                    background-color: {color};
                    color: white;
                    border: none;
                    border-radius: 10px;
                    padding: 8px 16px;
                    text-align: left;
                }}
                QPushButton:hover:enabled {{
                    background-color: {hover};
                }}
                QPushButton:disabled {{
                    opacity: 0.85;
                }}
                """
            )

    def _on_answer_clicked(self, chosen: int):
        q = self._questions[self._current]
        correct = q["correct_index"]

        for i, btn in enumerate(self._answer_buttons):
            btn.setEnabled(False)
            if i == correct:
                btn.setStyleSheet(
                    """
                    QPushButton {
                        background-color: #27ae60;
                        color: white;
                        border: 3px solid #1e8449;
                        border-radius: 10px;
                        padding: 8px 16px;
                        text-align: left;
                        font-weight: bold;
                    }
                    """
                )
            elif i == chosen and chosen != correct:
                btn.setStyleSheet(
                    """
                    QPushButton {
                        background-color: #c0392b;
                        color: white;
                        border: 3px solid #922b21;
                        border-radius: 10px;
                        padding: 8px 16px;
                        text-align: left;
                        font-weight: bold;
                    }
                    """
                )

        if chosen == correct:
            self._score += 1
            self._feedback_label.setStyleSheet("color: #27ae60;")
            self._feedback_label.setText("✓ Correct!")
        else:
            self._feedback_label.setStyleSheet("color: #e74c3c;")
            self._feedback_label.setText("✗ Wrong!")

        is_last = self._current == len(self._questions) - 1
        self._next_btn.setText("See Results" if is_last else "Next →")
        self._next_btn.show()

    def _next_question(self):
        self._current += 1
        if self._current >= len(self._questions):
            self._score_label.setText(
                f"Your score: {self._score} / {len(self._questions)}"
            )
            self._stack.setCurrentIndex(2)
        else:
            self._show_question()

    def _restart(self):
        self._current = 0
        self._score = 0
        self._show_question()
        self._stack.setCurrentIndex(1)
