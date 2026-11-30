import random
from enum import enum # Used enums prior. Python also has some. It's basically a fixed set of game options.

# ENUM game state
# Needs 4 states: waiting, cue active, cooldown, and game over.

# ENUM Press results
# Needs 3 states, hit, jumped gun, and ignored.

# Constansts
# Fire word, and fake wordS are cues. Each becomes a label. 
# Chances (i'm probably going to make fire 1/3 to 1/4 chances.)
# Most fakes allowed before FIRE is forced (i.e 3)

# Class, player

    #constructor (name, placement(p1, p2), lives)

        # two penalty flags, both false
        # penalty pending = jumped gun and will sit out next cue
        # locked = sitting out current cue

    # lose life: subtract one, never below zero
     
     #is out; return bool. true when lives are zero

    # give penalty: set penalty pending, jumping twice before the next cue won't stack

    # start cue: if a penalty is pending, lock out for this cue, clear pending flags

    # end cue: clear locked out

# Class, QuickDrawGame

# Constructor (p1, p2)
    # Private attributes, the players, state, cue word, and fake counter
    # State starts as waiting, cue is empty
    
    # Pick next cue, returns word
        # Fire or fake? Forced fire if full counter, otherwise roll with fire chance (random.random)
        # Fake: pick a random.choice and add 1 to the counter, then fire resets that counter.
        # Store as the current cue, set the state to an active cue (could do like CUE_ACTIVE)
        # Call start cue on both playres
        # return (word) as the window needs it
        
    # Ending cue (window calls when time is out)
        # Call end cue for both players
        # Clear current one and reset to waiting
        
    # Handling presses (p1 or p2 and returns result)
        # Order matters
        # 1. Cooldown or game over IGNORES the press
        # 2. Player is locked out, IGNORE
        # 3. Current cue is FIRE:
            #Set state to cooldown FIRST. Slower players press arrives later, hits the first check and gets ignored, so they lose a life. If they're out, the state is now game_over. Return hit
        # 4. Any other cues / no cue yet. Not counting pressing during waiting as jumping the gun
        
    # Start new round
        #Swatch back to WAITING, clear cue
    
    # Winner method should just return winning player OR none if nobody is out yet
    
    # needs players, state, and current cue for the window
