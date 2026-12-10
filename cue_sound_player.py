# Run from PyQt6.QtMultimedia import QSoundEffect. This checks sound support. Just a good double check.

# Note: Sound files
#.wav only
# One cue per word in lowercase: fire.wav, fish.wav, etc.

import QSoundEffect from PyQt6.QtMultimedia
import QUrl from PyQt6.QtCore
import Path from pathlib
# import fire/fake words from quick_draw_game.py

class SoundPlayer:
    # take sound folder path:
        # word -> QSoundEffect
        # build the list of each word
        # check that every expected file exists before you load anything and return missing ones
        # FileNotFoundError
        # this is because QSoundEffect doesn't raise an error on incorrect files.
        
        # Otherwise: one QSoundEffect per word, set the source (QUrl.fromLocalFile)
        # Loading at startup removes delay when the cues play (think roblox game loading)
        # Private enabled attribute, true to start
        
        def play(word):
            # play that words sound if enabled
            
        def enable(boolean):
            # for sound settings, placeholder
    