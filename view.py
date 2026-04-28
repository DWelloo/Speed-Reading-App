from PyQt6.QtWidgets import (QMainWindow,QApplication, 
    QLabel, QSlider, QSpinBox, QSizePolicy,
    QToolButton, QStyle, QLineEdit, QButtonGroup,
    QWidget, QVBoxLayout, QHBoxLayout)
from PyQt6.QtCore import Qt 
from PyQt6.QtGui import (QIcon, QIntValidator, 
    QFont, QShortcut, QAction, QActionGroup,
    QPalette, QColor)
from viewmodel import PlayerViewModel
from html import escape

WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600
FIRST_WIDGET_X = 150
FIRST_WIDGET_Y = 250

STANDARD_WIDTH = 100
STANDARD_HEIGHT = 30
TOOL_BUTTON_WIDTH = 120

MIN_WORDS_PER_MINUTE = 1
MAX_WORDS_PER_MINUTE = 1000
DEFAULT_WORDS_PER_MINUTE = 300
DEFAULT_FONT_SIZE = 16
DEFAULT_FONT = "Arial"

DARK_THEME_STYLESHEET = rf"src\speed_reading_app\styles\dark_style.qss"
BASIC_THEME_STYLESHEET = rf"src\speed_reading_app\styles\basic_style.qss"

from spritz_display_widget import SpritzDisplay
from quiz_window import QuizWindow

class MainWindow(QMainWindow):
    def __init__(self, vm):
        super().__init__()
        self.vm = vm if vm is not None else PlayerViewModel()
        # self._components = []
        style = self.style()
        # self.setStyleSheet("""
        # QToolButton:checked {
        #     background-color: #0078d7;
        #     color: white;
        #     border-radius: 6px;
        # }
        # """)
        self.setStyleSheet(self.load_stylesheet(BASIC_THEME_STYLESHEET))

        self.setWindowTitle("Speed Reading App")
        self.resize(WINDOW_WIDTH, WINDOW_HEIGHT)
        self._system_palette = QApplication.palette()
        menu_bar = self.menuBar()
        menu_bar.setNativeMenuBar(False) # żeby menu było widoczne na MacOS
        theme_menu = menu_bar.addMenu("Theme")

        theme_group = QActionGroup(self)
        theme_group.setExclusive(True)

        self.act_theme_system = QAction("System", self, checkable=True)
        self.act_theme_light = QAction("Light", self, checkable=True)
        self.act_theme_dark = QAction("Dark", self, checkable=True)

        for act in (self.act_theme_system, self.act_theme_light, self.act_theme_dark):
            theme_group.addAction(act)
            theme_menu.addAction(act)

        # domyślnie
        self.act_theme_system.setChecked(True)
        self.apply_theme("system")

        self.act_theme_system.triggered.connect(lambda: self.apply_theme("system"))
        self.act_theme_light.triggered.connect(lambda: self.apply_theme("light"))
        self.act_theme_dark.triggered.connect(lambda: self.apply_theme("dark"))

        central_widget = QWidget(self)
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(24, 24, 24, 24)
        main_layout.setSpacing(16)

        spritz = SpritzDisplay(self)
        spritz.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        # label = QLabel("Hello! Load text file to begin reading.")
        # label.setFont(QFont(DEFAULT_FONT, DEFAULT_FONT_SIZE))
        # label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        # label.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        # label.setTextFormat(Qt.TextFormat.RichText)

        slider = QSlider(Qt.Orientation.Horizontal)
        slider.setMinimum(MIN_WORDS_PER_MINUTE)
        slider.setMaximum(MAX_WORDS_PER_MINUTE)
        slider.setValue(DEFAULT_WORDS_PER_MINUTE)
        slider.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        slider.setMinimumHeight(STANDARD_HEIGHT)

        speed_box = QLineEdit()
        speed_box.setText(str(DEFAULT_WORDS_PER_MINUTE))
        speed_box.setValidator(QIntValidator(MIN_WORDS_PER_MINUTE, MAX_WORDS_PER_MINUTE, self))
        speed_box.setMaximumWidth(STANDARD_WIDTH)
        speed_box.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        speed_box.setFocusPolicy(Qt.FocusPolicy.ClickFocus)
        speed_box.editingFinished.connect(
            lambda: self.centralWidget().setFocus()
        )

        btn_group = QButtonGroup(self)
        btn_group.setExclusive(True)
        play_tool_button = QToolButton()
        play_tool_button.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        play_tool_button.setFixedWidth(TOOL_BUTTON_WIDTH)

        stop_tool_button = QToolButton()
        stop_tool_button.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        stop_tool_button.setFixedWidth(TOOL_BUTTON_WIDTH)
        
        reset_tool_button = QToolButton()
        reset_tool_button.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        reset_tool_button.setFixedWidth(TOOL_BUTTON_WIDTH)

        play_tool_button.setIcon(style.standardIcon(QStyle.StandardPixmap.SP_MediaPlay))
        stop_tool_button.setIcon(style.standardIcon(QStyle.StandardPixmap.SP_MediaPause))
        reset_tool_button.setIcon(style.standardIcon(QStyle.StandardPixmap.SP_MediaStop))
        play_tool_button.setCheckable(True)
        stop_tool_button.setCheckable(True)
        reset_tool_button.setCheckable(False)
        # przy wciśnięciu reset pamiętać, żeby odznaczyć play i stop
        btn_group.addButton(play_tool_button)
        btn_group.addButton(stop_tool_button)
        btn_group.addButton(reset_tool_button)
        # łączenie z ViewModel
        play_tool_button.clicked.connect(self.vm.play)
        stop_tool_button.clicked.connect(self.vm.pause)
        reset_tool_button.clicked.connect(self.vm.reset)
        self.vm.set_speed(slider.value())
        slider.valueChanged.connect(lambda value: self.vm.set_speed(value))
        speed_box.textChanged.connect(lambda text: self.vm.set_speed(int(text) if text else MIN_WORDS_PER_MINUTE))
        # self.vm.wordChanged.connect(label.setText)
        self.vm.wordChanged.connect(spritz.setWord)
        self.vm.speedChanged.connect(lambda speed: speed_box.setText(str(speed)))
        self.vm.speedChanged.connect(lambda speed: slider.setValue(speed))
        self.vm.playingChanged.connect(lambda playing: play_tool_button.setChecked(playing))  
        self.vm.playingChanged.connect(lambda playing: stop_tool_button.setChecked(not(playing)))

        load_btn = QToolButton()
        load_btn.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        load_btn.setFixedWidth(TOOL_BUTTON_WIDTH)
        load_btn.setIcon(style.standardIcon(QStyle.StandardPixmap.SP_ArrowUp))
        load_btn.clicked.connect(self.vm.load_text)

        evaluation_btn = QToolButton()
        evaluation_btn.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        evaluation_btn.setFixedWidth(TOOL_BUTTON_WIDTH)
        evaluation_btn.setIcon(style.standardIcon(QStyle.StandardPixmap.SP_FileDialogDetailedView))
        evaluation_btn.clicked.connect(self._open_quiz)

        fast_forward_btn = QToolButton()
        fast_forward_btn.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        fast_forward_btn.setFixedWidth(TOOL_BUTTON_WIDTH)
        fast_forward_btn.setIcon(style.standardIcon(QStyle.StandardPixmap.SP_MediaSkipForward))
        fast_forward_btn.clicked.connect(self.vm.fast_forward)

        fast_rewind_btn = QToolButton()
        fast_rewind_btn.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        fast_rewind_btn.setFixedWidth(TOOL_BUTTON_WIDTH)
        fast_rewind_btn.setIcon(style.standardIcon(QStyle.StandardPixmap.SP_MediaSkipBackward))
        fast_rewind_btn.clicked.connect(self.vm.fast_rewind)

        top_layout = QHBoxLayout()
        top_layout.addWidget(load_btn, alignment=Qt.AlignmentFlag.AlignLeft)
        top_layout.addWidget(evaluation_btn, alignment=Qt.AlignmentFlag.AlignLeft)
        top_layout.addStretch(1)

        speed_layout = QHBoxLayout()
        speed_layout.setSpacing(12)
        speed_layout.addWidget(slider, stretch=1)
        speed_layout.addWidget(speed_box, alignment=Qt.AlignmentFlag.AlignVCenter)

        controls_layout = QHBoxLayout()
        controls_layout.setSpacing(12)
        controls_layout.addStretch(1)
        controls_layout.addWidget(fast_rewind_btn)
        controls_layout.addWidget(play_tool_button)
        controls_layout.addWidget(stop_tool_button)
        controls_layout.addWidget(reset_tool_button)
        controls_layout.addWidget(fast_forward_btn)
        controls_layout.addStretch(1)

        main_layout.addLayout(top_layout)
        main_layout.addStretch(1)
        # main_layout.addWidget(label)
        main_layout.addWidget(spritz)
        main_layout.addLayout(speed_layout)
        main_layout.addLayout(controls_layout)
        main_layout.addStretch(2)

        # skróty klawiszowe
        key_shortcuts = []
        space_shortcut = QShortcut(Qt.Key.Key_Space, self)
        fast_forward_shortcut = QShortcut(Qt.Key.Key_Right, self)
        fast_rewind_shortcut = QShortcut(Qt.Key.Key_Left, self)
        reset_shortcut = QShortcut(Qt.Key.Key_R, self)
        key_shortcuts.extend([space_shortcut, fast_forward_shortcut, fast_rewind_shortcut, reset_shortcut])
        for shortcut in key_shortcuts:
            shortcut.setContext(Qt.ShortcutContext.ApplicationShortcut)
        space_shortcut.activated.connect(lambda: play_tool_button.click() if not play_tool_button.isChecked() else stop_tool_button.click())
        fast_forward_shortcut.activated.connect(lambda: fast_forward_btn.click())
        fast_rewind_shortcut.activated.connect(lambda: fast_rewind_btn.click())
        reset_shortcut.activated.connect(lambda: reset_tool_button.click())

    def _open_quiz(self):
        self._quiz_window = QuizWindow(self.vm)
        self._quiz_window.show()
        self.vm.generate_quiz_async()

    def apply_theme(self, mode: str):
        app = QApplication.instance()
        # app.setStyle("Fusion")  # spójny wygląd między platformami

        if mode == "system":
            app.setPalette(self._system_palette)
            app.setStyleSheet(self.load_stylesheet(BASIC_THEME_STYLESHEET))
            # app.setStyleSheet("")  # czyści ewentualny CSS
            return

        if mode == "light":
            app.setPalette(self._system_palette)  # zwykle ok jako jasny
            app.setStyleSheet(self.load_stylesheet(BASIC_THEME_STYLESHEET))
            # app.setStyleSheet("")
            return

        if mode == "dark":
            dark = QPalette()
            dark.setColor(QPalette.ColorRole.Window, QColor(30, 30, 30))
            dark.setColor(QPalette.ColorRole.WindowText, Qt.GlobalColor.white)
            dark.setColor(QPalette.ColorRole.Base, QColor(18, 18, 18))
            dark.setColor(QPalette.ColorRole.AlternateBase, QColor(30, 30, 30))
            dark.setColor(QPalette.ColorRole.ToolTipBase, Qt.GlobalColor.white)
            dark.setColor(QPalette.ColorRole.ToolTipText, Qt.GlobalColor.white)
            dark.setColor(QPalette.ColorRole.Text, Qt.GlobalColor.white)
            dark.setColor(QPalette.ColorRole.Button, QColor(45, 45, 45))
            dark.setColor(QPalette.ColorRole.ButtonText, Qt.GlobalColor.white)
            dark.setColor(QPalette.ColorRole.BrightText, Qt.GlobalColor.red)
            dark.setColor(QPalette.ColorRole.Highlight, QColor(90, 140, 255))
            dark.setColor(QPalette.ColorRole.HighlightedText, Qt.GlobalColor.black)

            app.setPalette(dark)
            app.setStyleSheet(self.load_stylesheet(DARK_THEME_STYLESHEET))
            return
        
    def load_stylesheet(self,path: str) -> str:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()

    def color_char(text: str, index: int, color="red"):
        text = escape(text)

        if index < 0 or index >= len(text):
            return text

        return (
            text[:index]
            + f'<span style="color:{color};">{text[index]}</span>'
            + text[index+1:]
        )
    

