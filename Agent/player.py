import os
import socket
import logging

import math

import typer
from typing_extensions import Annotated

import logger

from actor import ActorCritic
from agent import Agent
import board
import utils

DEFAULT_SOCKET = "/tmp/snake.sock"
X_GAME_SIZE = 20
Y_GAME_SIZE = 20
NUM_GAMES = 1

launcher = typer.Typer(help="Play the game")

@launcher.command()
def main(
    socket_path: Annotated[
            str, typer.Option("--socket", "-s", help=f"Path to the socket (default: {DEFAULT_SOCKET})")
    ] = DEFAULT_SOCKET,
    debug_enabled: Annotated[
            bool, typer.Option("-d", help="Enables debug logging")
        ] = False,
    ckpt_dir: Annotated[
            str, typer.Option("-c", help="Specify the path from where to load the last checkpoint")
        ] = "",
    x_size: Annotated[
            int, typer.Option("-x", help=f"Sets the width of the board (default: {X_GAME_SIZE})")
        ] = X_GAME_SIZE,
    y_size: Annotated[
            int, typer.Option("-y", help=f"Sets the height of the board (default: {Y_GAME_SIZE})")
        ] = Y_GAME_SIZE,
    n_games: Annotated[
                int, typer.Option("-g", help=f"Set the number of games in each iteraction (default: {NUM_GAMES})")
            ] = NUM_GAMES
):
    log = None
    if debug_enabled:
        log = logger.init_debug()
    else:
        log = logger.init()

    if len(ckpt_dir) == 0:
        log.error("Error source model not provided")
        os.exit(-1)

    policy = ActorCritic(input_shape=(x_size*y_size,), action_dim=4)
    utils.load_policy(policy, dir=ckpt_dir, only_weights=False)

    agent = Agent(policy=policy, logger=log)

    for _ in range(n_games):
        play_game(log, socket_path, agent, x_size, y_size)
    

def play_game(log: logging.Logger, socket_path: str, agent: Agent, x_size: int, y_size: int):
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as conn:
        conn.connect(socket_path)

        conn.sendall(("{\"xMax\":" + f"{x_size}" + ",\"yMax\":" + f"{y_size}" + "}").encode())

        flag_stop = False
        while not flag_stop:
            data = conn.recv(4096)
            game = board.Unmarshal(data)

            if not game.gameover:
                move = agent.predict(game)
                log.debug(f"[Main] Chose move: {move.name}")
                conn.sendall(move.marshal().encode())
            else:
                flag_stop = True
                log.info("[Main] GAME OVER")


if __name__ == "__main__":
    launcher()