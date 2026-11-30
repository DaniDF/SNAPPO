# Snake

| Creation           | make("game/Snake-v0")        |
| ------------------ | ---------------------------- |
| Actions            | Discrete                     |
| Manual control     | No                           |
| Action shape       | <code>(1,)</code>            |
| Action values      | <code>[0,3]</code>           |
| Observation shape  | <code>(HEIGHT, WIDTH)</code> |
| Observation values | <code>[0-3]</code>           |



## Description



## Environment parameters

### Init parameters

| Parameter                     | Possible values                                          | Description                                                  | Default value         |
| ----------------------------- | -------------------------------------------------------- | ------------------------------------------------------------ | --------------------- |
| <code>render_mode</code>      | <code>["human", "rgb_array", "unicode"]</code>           | Enables rendering formats                                    | ND                    |
| <code>encoding</code>         | <code>["native", "one-hot"]\|Callable[[int], Any]</code> | Sets how to encode observations                              | <code>"native"</code> |
| <code>width</code>            | <code>int [1, ...]</code>                                | Width of the board                                           | <code>20</code>       |
| <code>height</code>           | <code>int [1, ...]</code>                                | Height of the board                                          | <code>20</code>       |
| <code>max_moves</code>        |                                                          |                                                              |                       |
| <code>eat_apple_reward</code> | <code>float</code>                                       | Reward received when an apple is eaten (suggested positive)  | <code>1</code>        |
| <code>fault_penalty</code>    | <code>float</code>                                       | Penalty received when a invalid action is selected (suggested negative) | <code>-1</code>       |

### Reset options

| Parameter                     | Possible values           | Description                                 | Default value      |
| ----------------------------- | ------------------------- | ------------------------------------------- | ------------------ |
| <code>enable_recording</code> | <code>[True,False]</code> | Enable the recording of the current episode | <code>False</code> |



## Render modes

### Human

![](docs\imgs\human.png)



### RGB Array

![](docs\imgs\rgb_array.png)



### Unicode

![](docs\imgs\unicode.png)



## Observation space

### Encodings

| Native | One-hot   | Representation |
| ------ | --------- | -------------- |
| 0      | [1,0,0,0] | EMPTY          |
| 1      | [0,1,0,0] | SNAKE          |
| 2      | [0,0,1,0] | APPLE          |
| 3      | [0,0,0,1] | SNAKE_HEAD     |

#### Callable

A custom encoder can be provided by passing a user-defined function to the <code>encoding</code> argument. The function must accept a <code>int</code> as input and will be used to encode the observations of all agents from the <code>"native"</code> encoding.



## Action space

| Action | Behaviour |
| ------ | --------- |
| 0      | UP        |
| 1      | RIGHT     |
| 2      | DOWN      |
| 3      | LEFT      |



## Examples

```python
snake = make("game/Snake-v0", render_mode=None)
observation, info = snake.reset(options={"enable_recording": True})
snake.render()

done = False

while not done:
    action = snake.action_space.sample()

    observation, reward, termination, truncation, info = snake.step(action)
    snake.render()
    
    done = termination or truncation

recorder = snake.unwrapped.get_recorder()
event = recorder.get_next_event()
while event is not None:
    event.render(render_mode="human")
    print(event.get_actions())
    event = recorder.get_next_event()
    sleep(0.5)

snake.close()
```

