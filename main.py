from Game.snake_env.snake import Snake
from Game.snake_env.definitions import GameEntity

from typing_extensions import Annotated
import os
import typer
import logging

from Agent.agent import Agent
from Agent.actor import ActorCritic
import Agent.utils as utils
import Agent.logger as logger

NUM_GAMES = 100
NUM_ITERATIONS = 100
WIDTH_GAME_SIZE = 20
HEIGHT_GAME_SIZE = 20

REWARD_APPLE = 10.0
REWARD_STEP = -0.01
PENALTY_DEATH = -10.0
DISTANCE_REMAPPING = 0.1

launcher = typer.Typer(help="Play the game")

@launcher.command()
def main(
    debug_enabled: Annotated[
            bool, typer.Option("-d", help="Enables debug logging")
        ] = False,
    ckpt_dir: Annotated[
            str, typer.Option("-c", help="Specify the path where to save checkpoints, implicitly enables this feature (disabled otherwise)")
        ] = "",
    load_ckpt_enabled: Annotated[
            bool, typer.Option("-C", help="Enables the loading of the model and weights at startup. -c must be specified")
        ] = False,
    width: Annotated[
            int, typer.Option("-W", help=f"Sets the width of the board (default: {WIDTH_GAME_SIZE})")
        ] = WIDTH_GAME_SIZE,
    height: Annotated[
            int, typer.Option("-H", help=f"Sets the height of the board (default: {HEIGHT_GAME_SIZE})")
        ] = HEIGHT_GAME_SIZE,
    n_games: Annotated[
                int, typer.Option("-g", help=f"Set the number of games in each iteraction (default: {NUM_GAMES})")
            ] = NUM_GAMES,
    n_iterations: Annotated[
                int, typer.Option("-i", help=f"Set the number of iteractions (default: {NUM_ITERATIONS})")
            ] = NUM_ITERATIONS,
):
    log = None
    if debug_enabled:
        log = logger.init_debug()
    else:
        log = logger.init()

    flag_save_policy = len(ckpt_dir) > 0

    policy = ActorCritic(input_shape=(width*height*(GameEntity.SNAKE_HEAD.value-GameEntity.EMPTY.value+1),), action_dim=4, learning_rate=1e-3)

    if load_ckpt_enabled and len(ckpt_dir) == 0:
        log.error("[Main] Unspecified -c checkpoit dir when enabled -C option (loading model)")
        os._exit(-1)
    elif load_ckpt_enabled:
        utils.load_policy(policy, dir=ckpt_dir, only_weights=False)
    elif flag_save_policy:
        utils.save_policy(policy, dir=ckpt_dir, only_weights=False)

    agent = Agent(policy=policy, logger=log)

    for iteration in range(n_iterations):
        games_len_mean = 0
        for i in range(n_games):
            record = play_game(log, agent, width, height, record=True)
            games_len_mean = games_len_mean + (record.len() - games_len_mean)/(i+1)
    
        losses = agent.train(batch_size=n_games)
        log.info(f"[Main] Training iteration {iteration} losses: {losses} mean game len: {games_len_mean}")
        agent.clear_memory()

        if iteration > 10 and iteration%int(n_iterations/10) == int(n_iterations/10)-1:
            event = record.get_next_event()
            while event is not None:
                print(event.get_actions())
                event.render(render_mode="unicode")
                event = record.get_next_event()

            if flag_save_policy:
                actor_dir_path = os.path.join(ckpt_dir,"actor")
                critic_dir_path = os.path.join(ckpt_dir,"critic")

                os.makedirs(actor_dir_path, exist_ok=True)
                os.makedirs(critic_dir_path, exist_ok=True)
                utils.save_policy(policy, dir=ckpt_dir)

    if flag_save_policy:
        utils.save_policy(policy, dir=ckpt_dir)

def play_game(log: logging.Logger, agent: Agent, width: int, height: int, record: bool = False, seed: int|None = None):
    snake = Snake(width=width, height=height, max_moves=width*height*1000, eat_apple_reward=REWARD_APPLE, fault_penalty=PENALTY_DEATH)
    observation, _ = snake.reset(seed=seed, options={"enable_recording": record})

    snake_head_x, snake_head_y = get_position(observation, GameEntity.SNAKE_HEAD.value)
    apple_x, apple_y = get_position(observation, GameEntity.APPLE.value)
    old_apple_distance = abs(snake_head_x - apple_x) + abs(snake_head_y - apple_y)

    done = False
    while not done:
        move = agent.predict(observation)
        log.debug(f"[Main] Chose move: {move}")

        observation, reward, termination, truncation, _ = snake.step(move)

        done = termination or truncation

        if not done:
            snake_head_x, snake_head_y = get_position(observation, GameEntity.SNAKE_HEAD.value)
            apple_x, apple_y = get_position(observation, GameEntity.APPLE.value)
            apple_distance = abs(snake_head_x - apple_x) + abs(snake_head_y - apple_y)

            old_apple_distance = apple_distance

            score = -(apple_distance - old_apple_distance)*DISTANCE_REMAPPING + REWARD_STEP + reward
            agent.reward(score)
        else:
            agent.reward(reward, is_terminal=True)
            log.debug("[Main] GAME OVER")
    
    return snake.get_recorder()

def get_position(game, element):
    row = 0
    col = 0

    for row in range(game.shape[0]):
        for col in range(game.shape[1]):
            if game[row][col] == element:
                return col, row

if __name__ == "__main__":
    launcher()
