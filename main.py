""" Starts the game. """

import sys
from PyQt6.QtWidgets import QApplication
from game_window import GameWindow

def main() -> None:
    """ Creates the application, shows the game window. Starts up the event loop """
    
    application = QApplication(sys.argv)
    window = GameWindow()
    window.show()
    application.exec()
    
if __name__ == "__main__":
    main()