""" Connects the screens to the logic, sounds, and settings. """

# IMPORTS: There is a lot.

import random
from pathlib import Path
from typing import Callable, Optional, Union

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QKeyEvent, QPixmap
from PyQt6.QtWidgets import QLabel, QMainWindow

from cue_sound_player import CueSoundPlayer
from gui import Ui_MainWindow
from quick_draw_game import FAKE_WORDS, FIRE_WORD, Player, PressResult, QuickDrawGame
from settings_store import COLOR_CHOICES, SettingsStore

# Project File paths.
""" If the file location is changed in the project, change that here as well.
If you download from the Repository, it should work as intended normally. """

PROJECT_FOLDER = Path(__file__).resolve().parent
IMAGES_FOLDER = PROJECT_FOLDER / "IMGS_QuickDraw" 
SOUNDS_FOLDER = PROJECT_FOLDER / "SOUNDS_QuickDraw"
SETTINGS_FILE = PROJECT_FOLDER / "settings.csv"

# Timings by milliseconds
LIVES_SCREEN_TIME = 2000
STANDOFF_TIME = 1200
SHORTEST_WAIT = 1500
LONGEST_WAIT = 4000
CUE_WINDOW_TIME = 1500
GUNFIRE_TIME = 1500

# Keys
PLAYER_ONE_KEY = Qt.Key.Key_A
PLAYER_TWO_KEY = Qt.Key.Key_L # Opposing ends of the keyboard.
MENU_UP_KEYS = (Qt.Key.Key_W, Qt.Key.Key_Up)
MENU_DOWN_KEYS = (Qt.Key.Key_S, Qt.Key.Key_Down)
SELECT_KEYS = (Qt.Key.Key_Return, Qt.Key.Key_Enter)
BACK_KEY = Qt.Key.Key_Escape

# Screen for original images. 128x160 scaled by a factor of 3.
SCENE_WIDTH = 384
SCENE_HEIGHT = 480

# Images: Menus and Misc.
MENU_PLAY_IMAGE = "PlayQD.png"
MENU_OPTIONS_IMAGE = "OptionQD.png"
STANDOFF_IMAGE = "standoffQD.png"
JUMP_GUN_IMAGE = "JumpGunQD.png"
GUNFIRE_IMAGES = {1: "P1WinQD.png", 2: "P2WinQD.png"}
GAME_OVER_IMAGES = {1: "P1WinENDQD.png", 2: "P2WinENDQD.png"}

# Images: Lives.
""" Most of these are read off like so:
# of, Lives Lost (or LL), Player 1, # of, Lives Lost (or LL), Player 2 """

LIVES_IMAGES = {
    (3, 3): "LivesStartQD.png",
    (2, 3): "1LiveLostP1QD.png",
    (3, 2): "1LiveLostP2QD.png",
    (2, 2): "1LLP11LLP2.png",
    (2, 1): "1LLP12LLP2.png",
    (2, 0): "1LLP13LLP2.png",
    (1, 3): "2LivesLostP1QD.png",
    (3, 1): "2LivesLostP2QD.png",
    (1, 2): "2LLP11LLP1.png",
    (1, 1): "2LLP12LLP2.png",
    (1, 0): "2LLP13LLP2.png",
    (0, 3): "3LivesLostP1QD.png",
    (3, 0): "3LivesLostP2QD.png",
    (0, 2): "3LLP11LLP2.png",
    (0, 1): "3LLP12LLP2.png",
}

# Changed to be a little brighter for the dark background.
COLOR_HEX = {
    "Red": "#ff5c5c",
    "Blue": "#5ca8ff",
    "Green": "#6ee07a",
    "Purple": "#c58cff",
    "Yellow": "#ffe066",
}
ERROR_COLOR = "#ff5c5c"
SUCCESS_COLOR = "#6ee07a"
WARNING_COLOR = "#ffb347"
PLAIN_COLOR = "#f3e6d0"

class GameWindow(QMainWindow, Ui_MainWindow):
    """ The Quick Draw window, which includes the menu, options, the game and the game over."""

    def __init__(self) -> None:
        """ Build the window, load settings and sounds, and show the menu. """
        super().__init__()
        self.setupUi(self)  # Builds every widget from gui.py
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)  # Lets the window receive inputs.

        startup_warnings: list[str] = []

        self.__settings_store = SettingsStore(str(SETTINGS_FILE))
        try:
            self.__settings = self.__settings_store.load()
        except OSError:
            self.__settings = self.__settings_store.defaults()
            startup_warnings.append("Couldn't read settings.csv, so the defaults are in use.")

        self.__sound_player: Optional[CueSoundPlayer]
        try:
            self.__sound_player = CueSoundPlayer(SOUNDS_FOLDER, [FIRE_WORD] + FAKE_WORDS)
            self.__sound_player.set_enabled(bool(self.__settings["sound_on"]))
        except FileNotFoundError as error:
            self.__sound_player = None  # Words-only mode
            startup_warnings.append(f"Sound is off ({error}).")

        self.__game: Optional[QuickDrawGame] = None
        self.__menu_on_play = True  # Which menu option is highlighted

        # QTimer objects can be stopped. Leaving a game cancels it. 
        self.__lives_timer = self.__make_timer(self.__on_lives_screen_finished)
        self.__standoff_timer = self.__make_timer(self.__schedule_next_cue)
        self.__cue_delay_timer = self.__make_timer(self.__on_cue_delay_finished)
        self.__cue_window_timer = self.__make_timer(self.__on_cue_window_finished)
        self.__gunfire_timer = self.__make_timer(self.__show_lives_screen)

        self.player1ColorBox.addItems(COLOR_CHOICES)
        self.player2ColorBox.addItems(COLOR_CHOICES)
        self.saveButton.clicked.connect(self.save_settings)
        self.backButton.clicked.connect(self.show_menu)

        if startup_warnings:
            self.__show_message(self.menuMessageLabel, "\n".join(startup_warnings), WARNING_COLOR)

        self.show_menu()
        
# Switching Pages

    def show_menu(self) -> None:
        """ Stop any game in progress and show the main menu. """
        self.__stop_all_timers()
        self.__game = None
        self.__update_menu_image()
        self.stackedWidget.setCurrentWidget(self.menuPage)
        self.setFocus()

    def show_options(self) -> None:
        """ Fill the options page using the current settings and show that. """
        self.player1NameInput.setText(str(self.__settings["player1_name"]))
        self.player2NameInput.setText(str(self.__settings["player2_name"]))
        self.player1ColorBox.setCurrentText(str(self.__settings["player1_color"]))
        self.player2ColorBox.setCurrentText(str(self.__settings["player2_color"]))
        self.soundCheckBox.setChecked(bool(self.__settings["sound_on"]))
        self.optionsMessageLabel.clear()
        self.stackedWidget.setCurrentWidget(self.optionsPage)
        self.player1NameInput.setFocus()

# Options

    def save_settings(self) -> None:
        """ Validate the options page and save it. Runs per every Save click. """
        player1_name = self.player1NameInput.text().strip()
        player2_name = self.player2NameInput.text().strip()
        player1_color = self.player1ColorBox.currentText()
        player2_color = self.player2ColorBox.currentText()
        sound_on = self.soundCheckBox.isChecked()

        name_rule = "1 to 12 letters, numbers or spaces"
        if not SettingsStore.is_valid_name(player1_name):
            self.__show_message(self.optionsMessageLabel, f"Player 1's name must be {name_rule}.", ERROR_COLOR)
            return
        if not SettingsStore.is_valid_name(player2_name):
            self.__show_message(self.optionsMessageLabel, f"Player 2's name must be {name_rule}.", ERROR_COLOR)
            return
        if player1_name.lower() == player2_name.lower():
            self.__show_message(self.optionsMessageLabel, "The players need different names.", ERROR_COLOR)
            return
        if player1_color == player2_color:
            self.__show_message(self.optionsMessageLabel, "The players need different colors.", ERROR_COLOR)
            return

        new_settings: dict[str, Union[str, bool]] = {
            "player1_name": player1_name,
            "player2_name": player2_name,
            "player1_color": player1_color,
            "player2_color": player2_color,
            "sound_on": sound_on,
        }
        try:
            self.__settings_store.save(new_settings)
        except OSError:
            self.__show_message(self.optionsMessageLabel,
                                "Couldn't save settings.csv. Close it if it's open and retry.", ERROR_COLOR)
            return

        self.__settings = new_settings
        if self.__sound_player is not None:
            self.__sound_player.set_enabled(sound_on)
        self.__show_message(self.optionsMessageLabel, "Saved!", SUCCESS_COLOR)

    # ----- Game flow -----

    def start_match(self) -> None:
        """ Start a new match, refreshing players and lives screens."""
        self.__stop_all_timers()
        player_one = Player(str(self.__settings["player1_name"]), str(self.__settings["player1_color"]))
        player_two = Player(str(self.__settings["player2_name"]), str(self.__settings["player2_color"]))
        self.__game = QuickDrawGame(player_one, player_two)

        self.__show_message(self.player1NameLabel, player_one.name, COLOR_HEX[player_one.color])
        self.__show_message(self.player2NameLabel, player_two.name, COLOR_HEX[player_two.color])
        self.cueLabel.clear()
        self.gameStatusLabel.clear()
        self.stackedWidget.setCurrentWidget(self.gamePage)
        self.setFocus()
        self.__show_lives_screen()

    def __show_lives_screen(self) -> None:
        """ Show the hearts for both players, then continue after a pause. """
        if self.__game is None:
            return
        player_one, player_two = self.__game.players
        self.__show_image(self.sceneLabel, LIVES_IMAGES[(player_one.lives, player_two.lives)])
        self.cueLabel.clear()
        self.__lives_timer.start(LIVES_SCREEN_TIME)

    def __on_lives_screen_finished(self) -> None:
        """ After the lives screen there is a game over if someone is out. Otherwise, a new round starts. """
        if self.__game is None:
            return
        winner = self.__game.winner()
        if winner is not None:
            self.__show_game_over(winner)
        else:
            self.__start_round()

    def __start_round(self) -> None:
        """ Show the standoff, then start the round. """
        if self.__game is None:
            return
        self.__game.start_new_round()
        self.__show_image(self.sceneLabel, STANDOFF_IMAGE)
        self.cueLabel.clear()
        self.__show_message(self.gameStatusLabel, "Wait for it...", PLAIN_COLOR)
        self.__standoff_timer.start(STANDOFF_TIME)

    def __schedule_next_cue(self) -> None:
        """ Wait a random amount of time before the next cue. """
        self.__cue_delay_timer.start(random.randint(SHORTEST_WAIT, LONGEST_WAIT))

    def __on_cue_delay_finished(self) -> None:
        """ Show and play the next cue. """
        if self.__game is None:
            return
        cue = self.__game.pick_next_cue()
        self.__show_image(self.sceneLabel, STANDOFF_IMAGE)  # In case the jump-the-gun screen was up
        self.cueLabel.setText(cue)
        if self.__sound_player is not None:
            self.__sound_player.play(cue)

        sitting_out = [player.name for player in self.__game.players if player.locked_out]
        if sitting_out:
            self.__show_message(self.gameStatusLabel, f"{' and '.join(sitting_out)} must sit out.",
                                WARNING_COLOR)
        else:
            self.gameStatusLabel.clear()
        self.__cue_window_timer.start(CUE_WINDOW_TIME)

    def __on_cue_window_finished(self) -> None:
        """ The cue time is up, so it clears and waits for the next one to start."""
        if self.__game is None:
            return
        self.__game.end_cue()
        self.cueLabel.clear()
        self.gameStatusLabel.clear()
        self.__schedule_next_cue()

    def __handle_game_key(self, key: int) -> bool:
        """ React to a key press on the game page.

        :param key: The Qt key code.
        :return: True if the key was used. """
        
        if key == BACK_KEY:
            self.show_menu()
            return True
        if key == PLAYER_ONE_KEY:
            player_number = 1
        elif key == PLAYER_TWO_KEY:
            player_number = 2
        else:
            return False
        if self.__game is None:
            return True

        result = self.__game.handle_press(player_number)
        shooter = self.__game.get_player(player_number)

        if result == PressResult.HIT:
            self.__stop_all_timers()
            self.__show_image(self.sceneLabel, GUNFIRE_IMAGES[player_number])
            self.cueLabel.clear()
            self.__show_message(self.gameStatusLabel, f"{shooter.name} wins!", COLOR_HEX[shooter.color])
            self.__gunfire_timer.start(GUNFIRE_TIME)
        elif result == PressResult.JUMPED_GUN:
            self.__show_image(self.sceneLabel, JUMP_GUN_IMAGE)
            self.__show_message(self.gameStatusLabel,
                                f"{shooter.name} jumped the gun! They will sit out the next cue.", ERROR_COLOR)
        return True

    def __show_game_over(self, winner: Player) -> None:
        """ Show the game over page and the winner.

        :param winner: The player who won. """
        if self.__game is None:
            return
        winner_number = 1 if winner is self.__game.players[0] else 2
        self.__show_image(self.winnerImageLabel, GAME_OVER_IMAGES[winner_number])
        self.__show_message(self.winnerTextLabel, f"{winner.name} wins!", COLOR_HEX[winner.color])
        self.stackedWidget.setCurrentWidget(self.gameOverPage)
        self.setFocus()

# Keyboard

    def keyPressEvent(self, event: QKeyEvent) -> None:
        """ Handle key presses for the menu and game pages.

        Qt calls this automatically, so the name has to be spelled EXACTLY like this.

        :param event: The key press. """
        if event.isAutoRepeat():  # Holding a key sends repeats. ONLY the first one should count. Alas!
            super().keyPressEvent(event)
            return

        key = event.key()
        page = self.stackedWidget.currentWidget()
        handled = False

        if page is self.menuPage:
            handled = self.__handle_menu_key(key)
        elif page is self.gamePage:
            handled = self.__handle_game_key(key)
        elif page is self.gameOverPage:
            if key in SELECT_KEYS:
                self.start_match()
                handled = True
            elif key == BACK_KEY:
                self.show_menu()
                handled = True
        elif page is self.optionsPage and key == BACK_KEY:
            self.show_menu()
            handled = True

        if not handled:
            super().keyPressEvent(event)

    def __handle_menu_key(self, key: int) -> bool:
        """ Move the menu highlight or pick an option, like the planned menu.

        :param key: The Qt key code.
        :return: True if the key was used. """
        
        if key in MENU_UP_KEYS:
            self.__menu_on_play = True
            self.__update_menu_image()
            return True
        if key in MENU_DOWN_KEYS:
            self.__menu_on_play = False
            self.__update_menu_image()
            return True
        if key in SELECT_KEYS:
            if self.__menu_on_play:
                self.start_match()
            else:
                self.show_options()
            return True
        return False

    def __make_timer(self, callback: Callable[[], None]) -> QTimer:
        """ Create a single-shot timer that runs a method upon finish.

        :param callback: The method to run.
        :return: The new timer (not started yet). """
        
        timer = QTimer(self)
        timer.setSingleShot(True)
        timer.timeout.connect(callback)
        return timer

    def __stop_all_timers(self) -> None:
        """ Stop every round timer. """
        
        for timer in (self.__lives_timer, self.__standoff_timer, self.__cue_delay_timer,
                      self.__cue_window_timer, self.__gunfire_timer):
            timer.stop()

    def __update_menu_image(self) -> None:
        """ Show the menu screen with the current option highlighted. """
        self.__show_image(self.menuImageLabel, MENU_PLAY_IMAGE if self.__menu_on_play else MENU_OPTIONS_IMAGE)

    def __show_image(self, label: QLabel, file_name: str) -> None:
        """ Show an image from IMGS_QuickDraw.

        Qt doesn't raise an error for a missing image (it gives an empty pixmap),
        so a missing file shows its name, but doesn't crash. I've seen this before...

        :param label: The label to show the image on.
        :param file_name: The image's file name.
        """
        pixmap = QPixmap(str(IMAGES_FOLDER / file_name))
        if pixmap.isNull():
            label.setText(f"Missing image:\n{file_name}")
            return
        # FastTransformation keeps the pixel art sharp instead of blurry. Actually pretty cool.
        label.setPixmap(pixmap.scaled(SCENE_WIDTH, SCENE_HEIGHT, Qt.AspectRatioMode.KeepAspectRatio,
                                      Qt.TransformationMode.FastTransformation))

    @staticmethod
    def __show_message(label: QLabel, text: str, color: str) -> None:
        """ Show colored text on a label.

        :param label: The label to use.
        :param text: The text to show.
        :param color: A CSS color, e.g. "#ff5c5c" or "red". """
        
        label.setText(text)
        label.setStyleSheet(f"color: {color};")
# im dead