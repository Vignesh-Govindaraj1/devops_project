from enum import Enum
from typing import List, Optional
import random


class GamePhase(Enum):
    SETUP = "setup"
    RUNNING = "running"
    FINISHED = "finished"


class ActionType(Enum):
    SET_SHIP = "set_ship"
    SHOOT = "shoot"


class Ship:
    def __init__(self, name: str, length: int, location: Optional[List[str]] = None):
        self.name = name
        self.length = length
        self.location = location or []


class PlayerState:
    def __init__(self, name: str, ships: Optional[List[Ship]] = None, shots: Optional[List[str]] = None, successful_shots: Optional[List[str]] = None):
        self.name = name
        self.ships = ships or []
        self.shots = shots or []
        self.successful_shots = successful_shots or []


class BattleshipGameState:
    def __init__(self, idx_player_active: int, phase: GamePhase, winner: Optional[str], players: List[PlayerState]):
        self.idx_player_active = idx_player_active
        self.phase = phase
        self.winner = winner
        self.players = players


class BattleshipAction:
    def __init__(self, action_type: ActionType, ship_name: Optional[str] = None, location: Optional[List[str]] = None):
        self.action_type = action_type
        self.ship_name = ship_name
        self.location = location or []


class BattleshipGame:
    ship_types = {
        "carrier": 5,
        "battleship": 4,
        "cruiser": 3,
        "submarine": 3,
        "destroyer": 2,
    }

    def __init__(self):
        self.state = None
        self.reset()

    def reset(self):
        player1 = PlayerState(name="Player 1")
        player2 = PlayerState(name="Player 2")
        self.state = BattleshipGameState(
            idx_player_active=0,
            phase=GamePhase.SETUP,
            winner=None,
            players=[player1, player2],
        )

    def get_state(self) -> BattleshipGameState:
        return self.state

    def set_state(self, state: BattleshipGameState):
        self.state = state

    def apply_action(self, action: BattleshipAction):
        if action.action_type == ActionType.SET_SHIP:
            self._apply_set_ship(action)
        elif action.action_type == ActionType.SHOOT:
            self._apply_shoot(action)
        else:
            raise ValueError("Unknown action type")

    def _apply_set_ship(self, action: BattleshipAction):
        current_player = self.state.players[self.state.idx_player_active]

        if not action.location or len(action.location) != self.ship_types[action.ship_name]:
            raise ValueError(f"Invalid location for {action.ship_name}: {action.location}")

        if any(loc in [loc for ship in current_player.ships for loc in ship.location] for loc in action.location):
            raise ValueError(f"Ship {action.ship_name} placement overlaps with an existing ship.")

        current_player.ships.append(Ship(name=action.ship_name, length=len(action.location), location=action.location))

        self.state.idx_player_active = 1 - self.state.idx_player_active  # Switch active player

        if all(len(player.ships) == 5 for player in self.state.players):
            self.state.phase = GamePhase.RUNNING

    def _apply_shoot(self, action: BattleshipAction):
        opponent = self.state.players[1 - self.state.idx_player_active]
        target = action.location[0]

        # Prevent shooting the same location twice
        if target in opponent.shots:
            raise ValueError(f"Location {target} has already been shot.")
        
        # Log the action for debugging
        print(f"Player {self.state.idx_player_active} shoots at {target}")

        opponent.shots.add(target)

        # Check if a ship is hit
        for ship in opponent.ships:
            if target in ship:
                print(f"Hit detected on {target}")
                break
        else:
            print(f"Missed on {target}")

    def _next_player(self):
        """Switches to the next player."""
        self.state.idx_player_active = (self.state.idx_player_active + 1) % len(self.state.players)

# Random Player for Testing
class RandomPlayer:
    def select_action(self, state, actions):
        if actions:
            return random.choice(actions)
        return None
