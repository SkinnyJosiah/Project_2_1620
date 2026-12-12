""" Loads and plays cue sounds. """

from pathlib import Path

from PyQt6.QtCore import QUrl
from PyQt6.QtMultimedia import QSoundEffect


class CueSoundPlayer:
    """Plays one .wav file per cue word,  for example, FIRE -> fire.wav."""

    def __init__(self, sounds_folder: Path, words: list[str]) -> None:
        """Load a sound for every cue word.

        Raises FileNotFoundError if ANY sound file is missing. 

        :param sounds_folder: The folder holding the .wav files.
        :param words: Every cue word (FIRE and the fakes). """
        self.__sounds: dict[str, QSoundEffect] = {}
        self.__enabled = True

        # QSoundEffect doesn't raise an error if there is an bad file. Check all manually
        missing = [self.file_name_for(word) for word in words
                   if not (sounds_folder / self.file_name_for(word)).exists()]
        if missing:
            shown = ", ".join(missing[:3])
            if len(missing) > 3:
                shown += f" and {len(missing) - 3} more"
            raise FileNotFoundError(f"missing {shown}")

        # Load everything now so there's no delay when a cue plays
        for word in words:
            effect = QSoundEffect()
            effect.setSource(QUrl.fromLocalFile(str(sounds_folder / self.file_name_for(word))))
            self.__sounds[word] = effect

    @staticmethod
    def file_name_for(word: str) -> str:
        """ Sound file name for a word.

        :param word: A cue word, like "FISH".
        :return: Its file name, i.e. fish.wav"."""
        
        return f"{word.lower()}.wav"

    def play(self, word: str) -> None:
        """ Play a cue word's sound, if sound is on.

        :param word: The cue word to play. """
        
        if self.__enabled and word in self.__sounds:
            self.__sounds[word].play()

    def set_enabled(self, enabled: bool) -> None:
        """ Turn sound on or off.

        :param enabled: True for sound on. """
        self.__enabled = enabled