import numpy as np
from Game.snake_env.render import render_human_frame, render_rgb_frame, unicode_render

class RecordEvent:
    def __init__(self, action, board, render_mode: str|None = None):
        self._actions = action
        self._board = board
        self._render_mode = render_mode

    def get_board(self):
        return self._board

    def get_actions(self):
        return self._actions

    def render(self, render_mode: str|None = None):
        if render_mode == None:
            render_mode = self._render_mode

        board = np.array(self._board)
        
        if render_mode == "rgb_array":
            return render_rgb_frame(board)
        elif render_mode == "human":
            return render_human_frame(board)
        elif render_mode == "unicode":
            print(unicode_render(board), flush=True)
            return

class Recorder:
    _current_event = None

    def __new__(cls):
        raise RuntimeError("Use Replay.create() instead")

    @classmethod
    def create(cls, board, render_mode: str|None = None):
        result = super().__new__(cls)

        result.render_mode = render_mode
        result._history = [RecordEvent(action=None, board=board, render_mode=render_mode)]

        update_fn = lambda action,board: result._history.append(RecordEvent(action=action, board=board, render_mode=render_mode))

        return result, update_fn

    def get_next_event(self) -> RecordEvent|None:
        if len(self._history) == 0:
            return None
        
        if self._current_event == None:
            self._current_event = 0

        if self._current_event < len(self._history):
            result = self._history[self._current_event]
            self._current_event += 1
        else:
            result = None

        return result

    def rewind(self):
        if len(self._history) > 0:
            self._current_event = 0
        else:
            self._current_event = None

    def len(self):
        return len(self._history)