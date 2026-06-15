from typing import Any
import abc
import os
import sys
import subprocess
import importlib
import traceback
import pylint.lint
from mypy import api
from server.py.battleship import BattleshipGame, BattleshipGameState, BattleshipAction, GamePhase, ActionType

class Benchmark:

    COLOR_OKAY = '\033[92m'
    COLOR_FAIL = '\033[91m'
    COLOR_ENDC = '\033[0m'
    COLOR_RESULT = '\033[93m'

    def __init__(self, argv) :
        self.mode = argv[0]
        if self.mode == 'python':
            self.script = argv[1]
            self.game_server = Python_Game_Server(self.script)

    def run_tests(self, disable_features=False) -> None:
        os.system('color')

        print('--- Benchmark ---')
        if self.mode == 'python':
            print(f'Mode:   {self.mode}')
            print(f'Script: {self.script}')
        print()

        list_function_name = self.get_list_function_name()

        cnt_tests_valid = 0
        cnt_tests_total = 0
        cnt_points_valid = 0
        cnt_points_total = 0
        for function_name in list_function_name:

            function = getattr(self, function_name)
            id_test = function.__doc__.split(":")[0]
            points = int(function.__doc__.split(" ")[-2][1:])
            description = function.__doc__[len(id_test) + 2:]
            cnt_tests_total += 1
            cnt_points_total += points
            try:
                if disable_features:
                    os.environ["DISABLED_FEATURES"] = function_name
                function()
            except AssertionError as e:
                print(f'{self.COLOR_FAIL}{id_test}{self.COLOR_ENDC}: {description}')
                print(e)
            except Exception:
                print(f'{self.COLOR_FAIL}{id_test}{self.COLOR_ENDC}: {description}')
                print(traceback.format_exc())
            else:
                print(f'{self.COLOR_OKAY}{id_test}{self.COLOR_ENDC}: {description}')
                cnt_tests_valid += 1
                cnt_points_valid += points
            print()

        print(f'{self.COLOR_RESULT}Result{self.COLOR_ENDC}')
        print(f'Tests: {cnt_tests_valid}/{cnt_tests_total} valid', )
        print(f'Mark:  {cnt_points_valid}/{cnt_points_total} points', )
        print()

    def get_list_function_name(self) -> list[str]:
        list_function_name = []
        for attribute in dir(self):
            if attribute.startswith('__'):
                continue
            attribute_value = getattr(self, attribute)
            if callable(attribute_value):
                if attribute.startswith('test_'):
                    list_function_name.append(attribute)

        # sort by number in docstring
        list_function_nr = []
        for function_name in list_function_name:
            function = getattr(self, function_name)
            function_nr = function.__doc__.split(":")[0]
            list_function_nr.append(function_nr)
        list_zipped = zip(list_function_nr, list_function_name)
        list_function_name = [function_name for _, function_name in sorted(list_zipped)]

        return list_function_name


class Game_Server(metaclass=abc.ABCMeta):

    @abc.abstractmethod
    def reset(self) -> None:
        pass

    @abc.abstractmethod
    def set_state(self, state: Any) -> None:
        pass

    @abc.abstractmethod
    def get_state(self) -> Any:
        pass

    @abc.abstractmethod
    def print_state(self) -> None:
        pass

    @abc.abstractmethod
    def get_list_action(self) -> Any:
        pass

    @abc.abstractmethod
    def select_action(self) -> Any:
        pass

    @abc.abstractmethod
    def apply_action(self, action: Any) -> None:
        pass


class RandomPlayer:
    """Simple random player implementation."""
    def select_action(self, state: BattleshipGameState, actions: list[BattleshipAction]) -> BattleshipAction:
        """Select a random action."""
        if actions:
            import random
            return random.choice(actions)
        return None


class Python_Game_Server:
    def __init__(self, script):
        self.game = BattleshipGame()

    def reset(self):
        self.game.reset()

    def get_state(self):
        return self.game.get_state()

    def set_state(self, state):
        self.game.set_state(state)

    def apply_action(self, action):
        self.game.apply_action(action)

    def get_list_action(self):
        state = self.get_state()
        actions = []

        if state.phase == GamePhase.SETUP:
            for ship_name, length in self.game.ship_types.items():
                actions.append(BattleshipAction(action_type=ActionType.SET_SHIP, ship_name=ship_name))
        elif state.phase == GamePhase.RUNNING:
            valid_locations = [f"{chr(x)}{y}" for x in range(65, 75) for y in range(1, 11)]
            actions.extend(BattleshipAction(action_type=ActionType.SHOOT, location=[loc]) for loc in valid_locations)

        return actions


class Benchmark:
    def __init__(self, argv):
        self.script = argv

