""" Reads and writes settings.csv. """

import csv
import os
import typing from Union

COLOR_CHOICES = ("Red", "Blue", "Green", "Purple", "Yellow") # From Arduino LedColor Enum

MAX_NAME_LENGTH = 12

DEFAULT_SETTINGS : dict[str, Union[str, bool]] = {
    "player1_name": "Player 1",
    "player2_name": "Player 2",
    "player1_color": "Red",
    "player2_color": "Blue",
    "sound_on": True,
}

class SettingsStore:
    """ Saves and loads game settings in a CSV file. """

    def __init__(self, file_name: str = "settings.csv") -> None:
        """ Set up the store with the CSV file to use.

        :param file_name: Path of the settings CSV file.
        """
        self.__file_name = file_name
        
    @staticmethod
    def defaults() -> dict[str, Union[str, bool]]:
        """ Get a new copy of settings dictionary.

        :return: A new dictionary of the defaults. """
        return dict(DEFAULT_SETTINGS)

    def load(self) -> dict[str, Union[str, bool]]:
        """ Load the settings, keeping the default for invalid / missing.

        Raises OSError if the file exists but can't be read. Just delete and restart usually.

        :return: A settings dictionary. """
        
        settings = self.defaults()
        if not os.path.exists(self.__file_name):
            return settings  # First launch

        with open(self.__file_name, "r", newline="") as settings_file:
            reader = csv.reader(settings_file)
            next(reader, None)  # Skip the header row
            for row in reader:
                if len(row) < 2:
                    continue  # Skip blank rows too.
                setting, value = row[0], row[1]

                # Someone could hand-edit this file, so only keep values that pass
                if setting in ("player1_name", "player2_name") and self.is_valid_name(value):
                    settings[setting] = value.strip()
                elif setting in ("player1_color", "player2_color") and self.is_valid_color(value):
                    settings[setting] = value
                elif setting == "sound_on" and value in ("True", "False"):
                    settings[setting] = value == "True"

        # Two players can't end up with the same name or color. Just in case.
        if str(settings["player1_name"]).lower() == str(settings["player2_name"]).lower():
            settings["player1_name"] = DEFAULT_SETTINGS["player1_name"]
            settings["player2_name"] = DEFAULT_SETTINGS["player2_name"]
        if settings["player1_color"] == settings["player2_color"]:
            settings["player1_color"] = DEFAULT_SETTINGS["player1_color"]
            settings["player2_color"] = DEFAULT_SETTINGS["player2_color"]

        return settings

    def save(self, settings: dict[str, Union[str, bool]]) -> None:
        """ Writes settings to the file.

        Raises OSError if the file can't be written.

        :param settings: The settings dictionary to save. """
        
        with open(self.__file_name, "w", newline="") as settings_file:
            writer = csv.writer(settings_file)
            writer.writerow(["setting", "value"])
            for setting, value in settings.items():
                writer.writerow([setting, value])

    @staticmethod
    def is_valid_name(name: str) -> bool:
        """ Check a player name, 1 to max length. Letters, numbers, and spaces.

        :param name: The name to check.
        :return: True if the name is allowed. """
        
        stripped = name.strip()
        if not stripped or len(stripped) > MAX_NAME_LENGTH:
            return False
        return all(character.isalnum() or character == " " for character in stripped)

    @staticmethod
    def is_valid_color(color: str) -> bool:
        """ Checks that a color is a valid choice.

        :param color: the color name to check
        :return: True if it is in COLOR_CHOICES. """
        return color in COLOR_CHOICES

    
    