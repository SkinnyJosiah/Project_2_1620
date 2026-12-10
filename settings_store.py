import csv
import Path from pathlib

# constants needed here
# Color choices typically needed for LedColor Enum, just remove
# Starting lives 3
# Longest name allowed (start 12)
# Defaults (matching arduino defaults.)

class SettingStorage:

# take settings.csv and store as a private attribute

def load(): #Returns settings dictionary
    # Start from a copy of defaults so they don't change
    # IF the file DNE, return that copy
    # Open w/ newline=""
    # Skip header. For each row (setting, value):
        # Keep the value only if it passes validation methods below
        # Otherwise default (someone can edit the file and crash the game)
        # Lives: convert to an integer under try except ValueError
        # Sound mechanic: file holds a text true/fale boolean
        # return dict
        
        def save(): # will take settings dict, return none
            # Open in write instead of append, replace old settings
            # newline again
            # Header: setting, value
            # one row per setting
            
        # validate publicly since the window checks typed input and load checks
        # file values with them, each rule stays in one plays basiclaly
        # they dont need self (@staticmethod)
        
        # is valid name (takes string, returns boolean)
        # not empty after stripping spaces
        # no longer than max length
        # write the rule in docstring later
        
        #is valid lives (string, bool)
        # digits only
        
        