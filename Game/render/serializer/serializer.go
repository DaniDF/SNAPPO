package serializer

import (
	"encoding/json/v2"
	"game/gameplay"
)

type Serializer struct{}

// Creates a new serializer
func NewSerializer() Serializer {
	return Serializer{}
}

// Serialize the provide gameplay and reward in json.
// It creates an object containing "observation", "reward", "termination", "truncation"
func (_ Serializer) JsonSerialize(game gameplay.Gameplay, reward float32) string {
	result := map[string]any{}
	board := game.Board.Clone()
	board.Grid[board.Snake[0].Y][board.Snake[0].X] = gameplay.SNAKE_HEAD
	result["observation"] = board.Grid
	result["reward"] = reward
	result["termination"] = game.Terminated
	result["truncation"] = game.RemainingMoves == 0

	resultJSON, _ := json.Marshal(result)
	return string(resultJSON)
}
