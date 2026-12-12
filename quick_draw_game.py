""" Quick Draw! The rules, players, lives, cues, and penalties. """

import random
from enum import Enum
from typing import Optional

STARTING_LIVES = 3 # I'm keeping it here, the images mark 3. Can be changed for playing.
FIRE_WORD = "FIRE"

# Each fake starts with F, and I recorded in FL Studio, exported each with the name of the file.
# These are .wav files. Example being fish.wav.

# The tier system here doesn't matter, just to clarify placements.
FAKE_WORDS = [
    # Tier 1, plain F words.
    "FISH", "FROG", "FUDGE", "FORK", "FLAG", "FAN",
    # Tier 2, ends in the same "eye" sound as Fire
    "FIVE", "FINE", "FILE", "FIGHT", "FRIES",
    # Tier 3, sound the most like or include "Fire".
    "FIREFLY", "FIREWORKS", "FIREPLACE", "FIRST",
    ]

FIRE_CHANCE = 1/3 # Roughly one in three cues are "FIRE"
MAX_FAKES_IN_A_ROW = 3 # After this many fakes fire is FORCED so rounds do not drag. Can change.

class GameState(Enum):
    """ Where the game is currently, mirroring the prior C++ Arduino version. """
    
    WAITING = 1
    CUE_ACTIVE = 2
    COOLDOWN = 3
    GAME_OVER = 4
    
class PressResult(Enum):
    """ What happens as a key is pressed. """
    
    HIT = 1
    JUMPED_GUN = 2
    IGNORED = 3

class Player:
    """ Player class includes name, color, lives, and penaltied state. """
    
    def __init__(self, name: str, color: str, starting_lives: int = STARTING_LIVES) -> None:
        """ Player creation.
        
        :param name: Player's display name.
        :param color: The player's color name. i.e. "Red".
        :param starting_lives: How many lives the player starts with. """
        
        self.__name = name
        self.__color = color
        self.__lives = starting_lives
        self.__penalty_pending = False # Jumped the gun, penalty pending for next cue.
        self.__locked_out = False # Sitting out current cue
        
    @property # "a built‑in decorator that lets you define a method and access it like an attribute"
    def name(self) -> str:
        """ Player's display name. """
        return self.__name
    
    @property 
    def color(self) -> str:
        """ Player's color. """
        return self.__color
    
    @property 
    def lives(self) -> str:
        """ Player's lives left. """
        return self.__lives
    
    @property 
    def locked_out(self) -> bool:
        """ True while player is sitting out current cue. """
        return self.__locked_out
    
    @property 
    def lose_life(self) -> None:
        """ Takes away a life. """
        if self.__lives > 0:
            self.__lives -= 1
            
    def is_out(self) -> bool:
        """ Check if the player has lives left.
    
        :return: True, if the player has no lives. """
        return self.__lives == 0
    
    def give_penalty(self) -> None:
        """ Mark the player to sit the next cue out. Can't jump the gun twice. """
        self.__penalty_pending = True
        
    def start_cue(self) -> None:
        """ Called when a cue starts. This also locks out any pending penalties. """
        if self.__penalty_pending:
            self.__locked_out = True
            self.__penalty_pending = False
            
    def end_cue(self) -> None:
        """ Cue ends. Any sort of lockout is over at this point """
        self.__locked_out = False
        
    def clear_penalties(self) -> None:
        """ REMOVE every penalty. (New round start, mostly) """
        self.__penalty_pending = False
        self.__locked_out = False
        
class QuickDrawGame:
    """ Decides cues and what key presses mean. """
    
    def __init__(self, player_one: Player, player_two: Player) -> None:
        """ Start a game between the players. 
        
        :param player_one: Player one.
        :param player_two: Player two. """
        
        self.__players = (player_one, player_two)
        self.__state = GameState.WAITING
        self.__current_cue: Optional[str] = None
        self.__fakes_in_a_row = 0
        
    @property
    def players(self) -> tuple[Player, Player]:
        """ Both players. (player 1, player 2). """
        return self.__players
    
    @property
    def current_cue(self) -> Optional[str]:
        """ Current cue word showing, or None between cues. """
        return self.__current_cue
    
    def get_player(self, player_number: int) -> Player:
        """Look up a player by number.

        :param player_number: 1 or 2.
        :return: That player. """
        if player_number not in (1, 2):
            raise ValueError(f"Player number must be 1 or 2, not {player_number}") # Just in case
        return self.__players[player_number - 1]
        
    def pick_next_cue(self) -> str:
        """ Choose the next cue word. 
        
        return: The cue word, either FIRE_WORD or one of the FAKE_WORDS. """
        
        if self.__fakes_in_a_row >= MAX_FAKES_IN_A_ROW or random.random() < FIRE_CHANCE:
            cue = FIRE_WORD
            self.__fakes_in_a_row +=1
            
            self.__current_cue = cue
            self.__state = GameState.CUE_ACTIVE
            for player in self.__players:
                player.start_cue()
            return cue
        
        def end_cue(self) -> None:
            """ END the current cue. Lockouts done, game goes to waiting state """
            
            for player in self.__players:
                player.end_cue()
            self.current_cue = None
            if self.__state == GameState.CUE_ACTIVE:
                self.__state = GameState.WAITING
                
        def handle_press(self, player_numer: int) -> PressResult:
            """ Defines a key press in a certain order.

            :param player_number: 1 or 2.
            :return: HIT, JUMPED_GUN, or IGNORED """
            
             if self.__state in (GameState.COOLDOWN, GameState.GAME_OVER):
            return PressResult.IGNORED

            shooter = self.get_player(player_number)
            if shooter.locked_out:
                return PressResult.IGNORED  # Don't lock them twice
            
            if self.__current_cue == FIRE_WORD:
                # Cooldown goes first, slower press gets ignored.
                self.__state = GameState.COOLDOWN
                target = self.get_player(2 if player_number == 1 else 1)
                target.lose_life()
                if target.is_out():
                    self.__state = GameState.GAME_OVER
                return PressResult.HIT
            
            # Fake / No cue
            shooter.give_penalty()
            return PressResult.JUMPED_GUN
        
        def start_new_round(self) -> None:
        """ Reset for the next round. """
            if self.__state != GameState.GAME_OVER:
                self.__state = GameState.WAITING
            self.__current_cue = None
            self.__fakes_in_a_row = 0
            for player in self.__players:
                player.clear_penalties()
                
        def winner(self) -> Optional[Player]:
            """ Find the winner.

            :return: The winning player, or None if both players are still in the game """
            
            player_one, player_two = self.__players
            if player_two.is_out():
                return player_one
            of player_one is_out():
                return player_two
            return None
        
