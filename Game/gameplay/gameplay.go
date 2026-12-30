package gameplay

import (
	"errors"
	"game/engine"
)

const (
	SNAKE_HEAD engine.GameEntity = iota + engine.APPLE + 1
)

type Gameplay struct {
	Board          *engine.Board
	RemainingMoves uint
	Terminated     bool

	parameters gameplayParameters
}

type gameplayParameters struct {
	seed     *uint64
	width    uint8
	height   uint8
	maxMoves uint

	eatAppleReward float32
	faultPenalty   float32
}

type GameplayParametersOption func(*gameplayParameters)

// Default gameplay parameters
func defaultParameters() gameplayParameters {
	return gameplayParameters{
		seed:     nil,
		width:    20,
		height:   20,
		maxMoves: 100,

		eatAppleReward: 1,
		faultPenalty:   -1,
	}
}

// Use the provided seed during the gamaplay creation.
func WithSeed(seed *uint64) GameplayParametersOption {
	return func(gameplayParameters *gameplayParameters) {
		gameplayParameters.seed = seed
	}
}

// Use the provided width during the board creation.
func WithWidth(width uint8) GameplayParametersOption {
	return func(gameplayParameters *gameplayParameters) {
		gameplayParameters.width = width
	}
}

// Use the provided height during the board creation.
func WithHeight(height uint8) GameplayParametersOption {
	return func(gameplayParameters *gameplayParameters) {
		gameplayParameters.height = height
	}
}

// Sets the maximum number of allowed moves in the gameplay.
func WithMaxMoves(maxMoves uint) GameplayParametersOption {
	return func(gameplayParameters *gameplayParameters) {
		gameplayParameters.maxMoves = maxMoves
	}
}

// Sets the reward returned when an apple is eaten.
func WithEatAppleReward(eatAppleReward float32) GameplayParametersOption {
	return func(gameplayParameters *gameplayParameters) {
		gameplayParameters.eatAppleReward = eatAppleReward
	}
}

// Sets the penalty returned when the player commets a fault.
func WithFaultPenalty(faultPenalty float32) GameplayParametersOption {
	return func(gameplayParameters *gameplayParameters) {
		gameplayParameters.faultPenalty = faultPenalty
	}
}

// Creates a new gameplay with the provided parameters
func CreateNewGameplay(updateParameters ...GameplayParametersOption) (Gameplay, error) {
	parameters := defaultParameters()
	for _, updateParameter := range updateParameters {
		updateParameter(&parameters)
	}

	board, err := engine.CreateNewBoard(parameters.height, parameters.width, parameters.seed)
	if err != nil {
		return Gameplay{}, err
	}

	result := Gameplay{
		Board:          &board,
		RemainingMoves: parameters.maxMoves,

		parameters: parameters,
	}

	return result, nil
}

// Moves the snake in the specified direction by move.
// Returns the associated reward/penaly after the move is executed
// Returns error if the gameplay is already over.
func (gp *Gameplay) Move(move engine.Move) (float32, error) {
	if gp.Board.Gameover || gp.Terminated || gp.RemainingMoves == 0 {
		return gp.parameters.faultPenalty, errors.New("Game already ended")
	}

	gp.RemainingMoves--

	ateApple, err := gp.Board.Move(move)
	if err == engine.ErrAppleNoSpaceLeft {
		gp.Terminated = true
	} else if err != nil {
		gp.RemainingMoves = 0
		return gp.parameters.faultPenalty, err
	}

	result := float32(0)
	if ateApple {
		result = gp.parameters.eatAppleReward
	}

	return result, nil
}
