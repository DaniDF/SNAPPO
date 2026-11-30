package engine

import (
	"errors"
	"strings"
)

// Converts a string int the associated engine.Move, returns error if occours during the parsing.
func ParseMove(move string) (Move, error) {
	switch strings.ToUpper(move) {
	case "UP":
		return UP, nil
	case "RIGHT":
		return RIGHT, nil
	case "DOWN":
		return DOWN, nil
	case "LEFT":
		return LEFT, nil
	default:
		return UP, errors.New("Parse error")
	}
}
