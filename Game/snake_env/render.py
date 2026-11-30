from Game.snake_env.definitions import GameEntity

from functools import cache
import importlib
from pathlib import Path

TILE_SIZE = 32
FRAME_FILE = "frame.png"

@cache
def _import_pygame():
    return importlib.import_module("pygame")

@cache
def _create_window(h,w):
    pygame = _import_pygame()
    pygame.init()
    return pygame.display.set_mode((w * TILE_SIZE, h * TILE_SIZE))

@cache
def _get_colours():
    return {
        0: (161, 198, 35),  # grey for EMPTY
        1: (67, 82, 61),    # white for SNAKE
        2: (5, 79, 30),     # green for APPLE
        3: (35, 41, 32),    # white for SNAKE-HEAD
    }

@cache
def _get_tiles():
    pygame = _import_pygame()
    
    tiles = {
        0: pygame.image.load(str(Path(__file__).resolve().parent) + "/assets/empty.png"),
        1: pygame.image.load(str(Path(__file__).resolve().parent) + "/assets/snake.png"),
        2: pygame.image.load(str(Path(__file__).resolve().parent) + "/assets/apple.png"),
        3: pygame.image.load(str(Path(__file__).resolve().parent) + "/assets/snake_head.png"),
    }
    for key in tiles:
        tiles[key] = pygame.transform.scale(
            tiles[key],
            (TILE_SIZE, TILE_SIZE)
        )

    return tiles

def render_human_frame(board, window = None):
    h, w = board.shape
    
    pygame = _import_pygame()
    canvas = pygame.Surface((w*TILE_SIZE, h*TILE_SIZE))
    
    for y in range(h):
        for x in range(w):
            tile = board[y, x]
            canvas.blit(_get_tiles()[tile], (x*TILE_SIZE, y*TILE_SIZE))

    if window is None:
        window = _create_window(h,w)

    window.blit(canvas, (0, 0))
    pygame.display.update()
    pygame.image.save(canvas, FRAME_FILE)

def render_rgb_frame(board, window = None):
    h, w = board.shape
    
    pygame = _import_pygame()
    canvas = pygame.Surface((w*TILE_SIZE, h*TILE_SIZE))

    for y in range(h):
        for x in range(w):
            tile = board[y, x]

            pygame.draw.rect(
                canvas,
                _get_colours()[tile],
                (
                    x * TILE_SIZE,
                    y * TILE_SIZE,
                    TILE_SIZE,
                    TILE_SIZE,
                ),
            )

            # Grid lines
            pygame.draw.rect(
                canvas,
                (0, 0, 0),
                (
                    x * TILE_SIZE,
                    y * TILE_SIZE,
                    TILE_SIZE,
                    TILE_SIZE,
                ),
                width=1,
            )

    if window is None:
        window = _create_window(h,w)

    window.blit(canvas, (0, 0))
    pygame.display.update()
    pygame.image.save(canvas, FRAME_FILE)

def unicode_render(board):
    result = ""

    for row in range(len(board)):
        if row == 0:
            result += chr(0x2588)*(len(board[0])+2)*2 + "\n"

        result += chr(0x2588)*2
        for col in range(len(board[row])):
            result += _get_cell_render(GameEntity(board[row][col]))

        result += chr(0x2588)*2+"\n"

        if row == len(board[0])-1:
            result += chr(0x2588)*(len(board[0])+2)*2

    return result

def _get_cell_render(entity):
    if entity == GameEntity.EMPTY:
        return "  "
    elif entity == GameEntity.SNAKE:
        return chr(0x25A0) + " "
    elif entity == GameEntity.APPLE:
        return chr(0x25C9) + " "
    elif entity == GameEntity.SNAKE_HEAD:
        return chr(0x25CF) + " "
    else:
        return ""