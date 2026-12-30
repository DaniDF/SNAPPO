package engine

import (
	"errors"
	"math/rand/v2"
	"slices"
	"strconv"
	"strings"
)

var ErrAppleNoSpaceLeft = errors.New("Can't generate new apple: no space left")

type GameEntity uint8
type Move uint8

const (
	EMPTY GameEntity = iota
	SNAKE
	APPLE
)

const (
	UP Move = iota
	RIGHT
	DOWN
	LEFT
)

type Cell struct {
	X uint8 `json:"x"`
	Y uint8 `json:"y"`
}

// Compares this Cell with c. Returns true if both X and Y are equal.
func (cell Cell) equals(c Cell) bool {
	return cell.X == c.X && cell.Y == c.Y
}

// Generates a string version of this cell.
func (cell Cell) String() string {
	return "(" + strconv.Itoa(int(cell.X)) + "," + strconv.Itoa(int(cell.Y)) + ")"
}

type Board struct {
	Grid  [][]GameEntity `json:"grid"`
	Apple Cell           `json:"apple"`
	Snake []Cell         `json:"snake"`

	Height   uint8 `json:"height"`
	Width    uint8 `json:"width"`
	Gameover bool  `json:"gameover"`

	rand *rand.Rand `json:"-"`
}

// Initialise a new Board given X and Y sizes.
func CreateNewBoard(height uint8, width uint8, seed *uint64) (Board, error) {
	var seed1, seed2 uint64
	if seed != nil {
		seed1 = *seed
		seed2 = *seed << 1
	} else {
		seed1 = uint64(rand.Int64())
		seed2 = uint64(rand.Int64())
	}
	rand := rand.New(rand.NewPCG(seed1, seed2))

	grid := make([][]GameEntity, height)
	for row := range height {
		grid[row] = make([]GameEntity, width)

		for col := range row {
			grid[row][col] = EMPTY
		}
	}

	snake := []Cell{{X: 0, Y: 0}, {X: 0, Y: 0}}
	for !isSnakeValid(snake, height, width) {
		snake[0].X = uint8(rand.IntN(int(height)))
		snake[0].Y = uint8(rand.IntN(int(height)))
		snake[1].X = snake[0].X + uint8(rand.IntN(2)-1)
		snake[1].Y = snake[0].Y + uint8(rand.IntN(2)-1)
	}

	apple, err := generateNewApple(snake, height, width, rand)
	if err != nil {
		return Board{}, err
	}

	grid[apple.Y][apple.X] = APPLE
	grid[snake[0].Y][snake[0].X] = SNAKE
	grid[snake[1].Y][snake[1].X] = SNAKE

	return Board{
		Grid:  grid,
		Apple: apple,
		Snake: snake,

		Width:    width,
		Height:   height,
		Gameover: false,

		rand: rand,
	}, nil
}

func (board Board) getGrid() [][]GameEntity {
	if board.Grid == nil {
		return nil
	}

	var result = make([][]GameEntity, len(board.Grid))
	for i := range board.Grid {
		result[i] = slices.Clone(board.Grid[i])
	}

	return result
}

func (board Board) getApple() Cell {
	return board.Apple
}

func (board Board) getSnake() []Cell {
	return slices.Clone(board.Snake)
}

func (board Board) getGameover() bool {
	return board.Gameover
}

// Generates a string version representing the snake.
func (board Board) GetSnakeString() string {
	var result strings.Builder

	for _, cell := range board.Snake {
		result.WriteString(cell.String())
	}

	return result.String()
}

func (board Board) Clone() Board {
	return Board{
		Grid:  board.getGrid(),
		Apple: board.getApple(),
		Snake: board.getSnake(),

		Height:   board.Height,
		Width:    board.Width,
		Gameover: board.getGameover(),
	}
}

/*
Move snake in the specified direction.
Allowed directions: engine.UP, engine.DOWN, engine.LEFT, engine.RIGHT.
Returns true if the snake ate an apple or an error if the new cell of the snake's head is: out-of-bound, the snake itself (cannibalism).
*/
func (board *Board) Move(direction Move) (bool, error) {
	shiftCell := Cell{X: 0, Y: 0}

	switch direction {
	case UP:
		if int(board.Snake[0].Y)-1 < 0 {
			board.Gameover = true
			return false, errors.New("New cell out of bound")
		}
		shiftCell = Cell{X: board.Snake[0].X, Y: board.Snake[0].Y - 1}

	case DOWN:
		shiftCell = Cell{X: board.Snake[0].X, Y: board.Snake[0].Y + 1}

	case LEFT:
		if int(board.Snake[0].X)-1 < 0 {
			board.Gameover = true
			return false, errors.New("New cell out of bound")
		}

		shiftCell = Cell{X: board.Snake[0].X - 1, Y: board.Snake[0].Y}

	case RIGHT:
		shiftCell = Cell{X: board.Snake[0].X + 1, Y: board.Snake[0].Y}

	default:
		return false, errors.New("Invalid move")
	}

	err := board.validateMove(shiftCell)
	if err != nil {
		board.Gameover = true
		return false, err
	}

	ateApple := board.Grid[shiftCell.Y][shiftCell.X] == APPLE
	return ateApple, board.shiftSnakeToCell(shiftCell)
}

// Checks if moving the snake's head into the defined cell is valid or not
func (board Board) validateMove(cell Cell) error {
	if board.Gameover {
		return errors.New("Game is already over")
	} else if cell.Y >= board.Height || cell.X >= board.Width {
		return errors.New("New cell out of bound")
	} else if slices.Contains(board.Snake, cell) {
		return errors.New("New cell is cannibalism")
	}

	return nil
}

// Moves the snake's head into the provided cell and the rest of the snake accordingly
func (board *Board) shiftSnakeToCell(cell Cell) error {
	if cell.equals(board.Apple) {
		board.Snake = append(board.Snake, board.Snake[len(board.Snake)-1])
		copy(board.Snake[2:], board.Snake[1:])
		board.Snake[1] = board.Snake[0]
		board.Snake[0] = cell
		board.Grid[cell.Y][cell.X] = SNAKE

		apple, err := generateNewApple(board.Snake, board.Height, board.Width, board.rand)
		if err != nil {
			return err
		}

		board.Apple = apple
		board.Grid[board.Apple.Y][board.Apple.X] = APPLE

	} else {
		shiftPosition := cell
		for i := range len(board.Snake) {
			temp := board.Snake[i]

			board.Snake[i].X = shiftPosition.X
			board.Snake[i].Y = shiftPosition.Y
			board.Grid[shiftPosition.Y][shiftPosition.X] = SNAKE

			shiftPosition = temp
			board.Grid[shiftPosition.Y][shiftPosition.X] = EMPTY
		}
	}

	return nil
}

// Generates a new valid apple given the grid size and the snake position, returns an error if there is no space left.
func generateNewApple(snake []Cell, height uint8, width uint8, rand *rand.Rand) (Cell, error) {
	if len(snake) == int(width)*int(height) { // If the snake occupies all the cells => GAMEOVER
		return Cell{}, ErrAppleNoSpaceLeft
	}

	apple := Cell{X: snake[0].X, Y: snake[0].Y}

	for slices.Contains(snake, apple) {
		apple.X = uint8(rand.IntN(int(width)))
		apple.Y = uint8(rand.IntN(int(height)))
	}

	return apple, nil
}

/*
Checks if the provided snake is valid.
Eg. No invalid turns, no 45° turns
*/
func isSnakeValid(snake []Cell, height uint8, width uint8) bool {
	result := true

	for i := range len(snake) - 1 {
		result = result &&
			!snake[i+1].equals(snake[i]) &&
			snake[i+1].Y < height && snake[i+1].X < width &&
			((snake[i].X == snake[i+1].X) || (snake[i].Y == snake[i+1].Y)) // The snake can only make 90° turns
	}

	return result
}
