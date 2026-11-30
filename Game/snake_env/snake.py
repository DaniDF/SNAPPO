from typing import Callable, Any
from functools import cache

from Game.snake_env.definitions import GameEntity, Action
from Game.snake_env.record import Recorder
import Game.snake_env.render as render

import ctypes
from pathlib import Path

from gymnasium import spaces, Env
import numpy as np
import json

DEFAULT_ENCODING = "native"
DEFAULT_WIDTH = 20
DEFAULT_HEIGHT = 20
DEFAULT_MAX_MOVES = 100
DEFAULT_EAT_APPLE_REWARD = 1
DEFAULT_FAULT_PENALTY = -1

lib = ctypes.CDLL(str(Path(__file__).resolve().parent) + "/lib/libsnake.so")

lib.InitEnvironment.argtypes = [
    ctypes.c_uint64, # seed: uint64
    ctypes.c_uint,   # height: uint8
    ctypes.c_uint,   # width: uint8
    ctypes.c_size_t, # maxMoves: uint
    ctypes.c_float,  # eatAppleReward: float32
    ctypes.c_float,  # faultPenalty: float32
]
lib.InitEnvironment.restype = ctypes.c_void_p

lib.StepEnvironment.argtypes = [ctypes.c_char_p]
lib.StepEnvironment.restype = ctypes.c_void_p

lib.FreeCString.argtypes = [ctypes.c_void_p]
lib.FreeCString.restype = None

class Snake(Env):
    metadata = {
        "name": "Snake-v0",
        "render_modes": ["human", "rgb_array", "unicode"],
        "render_fps": 1,
        "encodings": ["native", "one-hot"]
    }

    _recorder = None
    _recorder_update = None

    def __init__(self,
                 render_mode: str = None,
                 encoding: str|Callable[[int], Any] = DEFAULT_ENCODING,
                 width: int = DEFAULT_WIDTH,
                 height: int = DEFAULT_HEIGHT,
                 max_moves: int = DEFAULT_MAX_MOVES,
                 eat_apple_reward: float = DEFAULT_EAT_APPLE_REWARD,
                 fault_penalty: float = DEFAULT_FAULT_PENALTY
                 ):
        self._init_env = lambda seed: lib.InitEnvironment(seed, width, height, max_moves, eat_apple_reward, fault_penalty)

        self._width = width
        self._height = height

        self.observation_space = spaces.Box(
            low=GameEntity.EMPTY.value,
            high=GameEntity.SNAKE_HEAD.value,
            shape=(self._height, self._width),
            dtype=np.int64
            )
        self.action_space = spaces.Discrete(Action.LEFT.value - Action.UP.value + 1)

        assert render_mode is None or render_mode in self.metadata["render_modes"]
        self.render_mode = render_mode

        assert encoding is None or encoding in self.metadata["encodings"] or callable(encoding)
        if encoding is None:
            self.encoding = self.metadata["encodings"][0]
        else:
            self.encoding = encoding

    def reset(self, seed=None, options=None):
        infos = {}

        result_pointer = self._init_env(0 if seed is None else seed)

        if not result_pointer:
            raise RuntimeError("Reset returned NULL")
        try:
            result_bytes = ctypes.string_at(result_pointer)
            result = json.loads(result_bytes.decode("utf-8"))
            self.observation = result["observation"]

            result = self._encode(result)

            if options is not None and "enable_recording" in options and options["enable_recording"]:
                self._recorder, self._recorder_update = Recorder.create(result["observation"])
            else:
                self._recorder = None
                self._recorder_update = None
            
            return result["observation"], infos
        finally:
            lib.FreeCString(result_pointer)

    def step(self, action):
        action = action.name if isinstance(action, Action) else Action(action).name
        infos = {}
        result_pointer = lib.StepEnvironment(json.dumps(action).encode("utf-8"))
        
        if not result_pointer:
            raise RuntimeError("StepEnvironment returned NULL")
    
        try:
            result_bytes = ctypes.string_at(result_pointer)
            result = json.loads(result_bytes.decode("utf-8"))
            self.observation = result["observation"]

            result = self._encode(result)

            if self._recorder_update is not None:
                self._recorder_update(action=action, board=result["observation"])

            return result["observation"], result["reward"], result["termination"], result["truncation"], infos
        finally:
            lib.FreeCString(result_pointer)

    def render(self):
        board = np.array(self.observation)

        if self.render_mode == "rgb_array":
            return render.render_rgb_frame(board)
        elif self.render_mode == "human":
            return render.render_human_frame(board)
        elif self.render_mode == "unicode":
            print(render.unicode_render(board), flush=True)
            return

    def get_recorder(self) -> Recorder:
        return self._recorder

    def _encode(self, update):
        if self.encoding == "one-hot":
            update["observation"] = np.eye(GameEntity.APPLE.value+1)[update["observation"]]
        elif callable(self.encoding):
            update["observation"] = np.array([[self.encoding(cell) for cell in row] for row in update["observation"]])
        else:
            update["observation"] = np.array(update["observation"])

        return update

def create_snake(render_mode: str = None,
                 encoding: str|Callable[[int], Any] = DEFAULT_ENCODING,
                 width: int = DEFAULT_WIDTH,
                 height: int = DEFAULT_HEIGHT,
                 max_moves: int = DEFAULT_MAX_MOVES,
                 eat_apple_reward: float = DEFAULT_EAT_APPLE_REWARD,
                 fault_penalty: float = DEFAULT_FAULT_PENALTY
                 ) -> Snake:
    return Snake(render_mode=render_mode,
                 encoding=encoding,
                 width=width,
                 height=height,
                 max_moves=max_moves,
                 eat_apple_reward=eat_apple_reward,
                 fault_penalty=fault_penalty
                 )