package main

/*
#include <stdlib.h>
*/
import "C"
import (
	"context"
	"encoding/json"
	"fmt"
	"game/engine"
	"game/gameplay"
	"game/render/serializer"
	"unsafe"
)

type environment struct {
	ctx      context.Context
	game     gameplay.Gameplay
	renderer serializer.Serializer
}

var env environment

//export InitEnvironment
func InitEnvironment(seed uint64, height uint8, width uint8, maxMoves uint, eatAppleReward float32, faultPenalty float32) *C.char {
	params := []gameplay.GameplayParametersOption{
		gameplay.WithWidth(width),
		gameplay.WithHeight(height),
		gameplay.WithMaxMoves(maxMoves),
		gameplay.WithEatAppleReward(eatAppleReward),
		gameplay.WithFaultPenalty(faultPenalty),
	}
	if seed != 0 {
		temp := uint64(seed)
		params = append(params, gameplay.WithSeed(&temp))
	}

	gp, err := gameplay.CreateNewGameplay(params...)
	if err != nil {
		panic("Impossible to generate the environment with this parameters: " + err.Error())
	}

	env = environment{
		ctx:      context.Background(),
		game:     gp,
		renderer: serializer.NewSerializer(),
	}

	return C.CString(env.renderer.JsonSerialize(env.game, 0))
}

//export StepEnvironment
func StepEnvironment(actionJSONC *C.char) *C.char {
	actionJSON := C.GoString(actionJSONC)

	var moveStr string
	if err := json.Unmarshal([]byte(actionJSON), &moveStr); err != nil {
		fmt.Println("Error while unmarshaling actions: ", err.Error())
		return C.CString(env.renderer.JsonSerialize(env.game, 0))
	}

	move, err := engine.ParseMove(moveStr)
	if err != nil {
		panic(fmt.Sprintf("Error while parsing the move (%s): %s\n", moveStr, err.Error()))
	}

	reward, err := env.game.Move(move)
	if err != nil {
		//fmt.Printf("Error while executing the move (%v): %s\n", move, err.Error())
		return C.CString(env.renderer.JsonSerialize(env.game, reward))
	}

	return C.CString(env.renderer.JsonSerialize(env.game, reward))
}

//export FreeCString
func FreeCString(value *C.char) {
	C.free(unsafe.Pointer(value))
}
