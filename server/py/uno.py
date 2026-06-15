from enum import Enum
from typing import List, Optional
import random


class GamePhase(Enum):
    """Game phases."""
    SETUP = "SETUP"
    PLAYING = "PLAYING"
    FINISHED = "FINISHED"


class Card:
    """Represents a single Uno card."""
    def __init__(self, color: str, number: Optional[int] = None, symbol: Optional[str] = None):
        self.color = color
        self.number = number
        self.symbol = symbol

    def __repr__(self):
        return f"Card(color={self.color}, number={self.number}, symbol={self.symbol})"

    def __eq__(self, other):
        return (
            self.color == other.color and
            self.number == other.number and
            self.symbol == other.symbol
        )

    def __hash__(self):
        return hash((self.color, self.number, self.symbol))


class Action:
    """Represents an action a player can take."""
    def __init__(self, card: Optional[Card], color: Optional[str] = None, draw: Optional[int] = None, uno: bool = False):
        self.card = card
        self.color = color
        self.draw = draw
        self.uno = uno

    def __repr__(self):
        return f"Action(card={self.card}, color={self.color}, draw={self.draw}, uno={self.uno})"

    def __eq__(self, other):
        return (
            self.card == other.card and
            self.color == other.color and
            self.draw == other.draw and
            self.uno == other.uno
        )


class PlayerState:
    """Represents the state of a player."""
    def __init__(self, name: str):
        self.name = name
        self.list_card: List[Card] = []

    def __repr__(self):
        return f"PlayerState(name={self.name}, list_card={self.list_card})"


class GameState:
    """Represents the overall game state."""
    CNT_HAND_CARDS = 7  # Number of cards in a player's initial hand

    def __init__(self, cnt_player: int, list_card_draw: Optional[List[Card]] = None, idx_player_active: int = 0, list_card_discard: Optional[List[Card]] = None, color: Optional[str] = None):
        self.cnt_player = cnt_player
        self.idx_player_active = idx_player_active
        self.direction = 1
        self.phase = GamePhase.SETUP
        self.list_card_draw: List[Card] = list_card_draw if list_card_draw else []
        self.list_card_discard: List[Card] = list_card_discard if list_card_discard else []
        self.list_player: List[PlayerState] = [PlayerState(name=f"Player {i+1}") for i in range(cnt_player)]
        self.cnt_to_draw = 0
        self.color = color

    def __repr__(self):
        return (
            f"GameState(cnt_player={self.cnt_player}, idx_player_active={self.idx_player_active}, "
            f"direction={self.direction}, phase={self.phase}, list_card_draw={self.list_card_draw}, "
            f"list_card_discard={self.list_card_discard}, list_player={self.list_player}, color={self.color})"
        )


class UnoGameServer:
    """The main game server that handles Uno game logic."""
    def __init__(self):
        self.state: Optional[GameState] = None

    def reset(self):
        """Resets the game state."""
        self.state = None

    def set_state(self, state: GameState):
        """Sets the game state."""
        self.state = state
        self.state.phase = GamePhase.PLAYING
        if len(self.state.list_card_discard) == 0:
            self.state.list_card_discard.append(self.state.list_card_draw.pop())

        # Handle initial card effects
        top_card = self.state.list_card_discard[-1]
        if top_card.symbol == "draw2":
            self.state.cnt_to_draw += 2
        elif top_card.symbol == "reverse" and self.state.cnt_player > 2:
            self.state.direction *= -1
        elif top_card.symbol == "skip":
            self._next_player()

    def get_state(self) -> GameState:
        """Gets the current game state."""
        return self.state

    def get_list_action(self) -> List[Action]:
        """Determines the possible actions for the active player."""
        if not self.state:
            return []

        active_player = self.state.list_player[self.state.idx_player_active]
        discard_top = self.state.list_card_discard[-1] if self.state.list_card_discard else None

        actions = []

        for card in active_player.list_card:
            if (
                card.color == discard_top.color or
                card.number == discard_top.number or
                card.symbol == discard_top.symbol or
                card.color == "any"
            ):
                actions.append(Action(card=card, color=card.color))

        if len(active_player.list_card) == 2:
            for action in actions:
                action.uno = True

        actions.append(Action(card=None, draw=1))

        return actions

    def apply_action(self, action: Action):
        """Applies an action to the game state."""
        if not self.state:
            return

        active_player = self.state.list_player[self.state.idx_player_active]

        if action.card:
            active_player.list_card.remove(action.card)
            self.state.list_card_discard.append(action.card)

            if len(active_player.list_card) == 0:
                self.state.phase = GamePhase.FINISHED
                return

            if action.card.symbol == "draw2":
                self.state.cnt_to_draw += 2
            elif action.card.symbol == "reverse" and self.state.cnt_player > 2:
                self.state.direction *= -1
            elif action.card.symbol == "skip":
                self._next_player()
            elif action.card.symbol == "wilddraw4":
                self.state.cnt_to_draw += 4

        elif action.draw:
            for _ in range(self.state.cnt_to_draw or action.draw):
                if self.state.list_card_draw:
                    active_player.list_card.append(self.state.list_card_draw.pop())
                else:
                    self._reshuffle_discard_into_draw()
            self.state.cnt_to_draw = 0

        self._next_player()

    def _next_player(self):
        """Advances to the next player."""
        if self.state.phase == GamePhase.FINISHED:
            return

        self.state.idx_player_active = (
            self.state.idx_player_active + self.state.direction
        ) % self.state.cnt_player

    def _reshuffle_discard_into_draw(self):
        """Reshuffles discard pile into draw pile when the draw pile is empty."""
        self.state.list_card_draw = self.state.list_card_discard[:-1]
        self.state.list_card_discard = [self.state.list_card_discard[-1]]
        random.shuffle(self.state.list_card_draw)


if __name__ == "__main__":
    game_server = UnoGameServer()

    # Example of setting up a game state
    state = GameState(cnt_player=2)
    game_server.set_state(state)

    print("Initial Game State:")
    print(game_server.get_state())

