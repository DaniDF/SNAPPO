from enum import Enum

class GameEntity(Enum):
    EMPTY = 0
    SNAKE = 1
    APPLE = 2
    SNAKE_HEAD = 3

class Action(Enum):
    UP = 0
    RIGHT = 1
    DOWN = 2
    LEFT = 3