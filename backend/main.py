from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import sys
import os

sys.path.append(os.path.dirname(__file__))

from database import init_db, get_game, get_suspects
from generator import generate_game
from interrogator import ask_suspect, accuse

app = FastAPI(title="Murder Mystery")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

init_db()


@app.get("/")
def health_check():
    return {"status": "Murder Mystery running"}


@app.post("/new-game")
async def new_game():
    return generate_game()


@app.post("/ask")
async def ask(payload: dict):
    return ask_suspect(
        game_id=payload.get("game_id"),
        suspect_id=payload.get("suspect_id"),
        question=payload.get("question")
    )


@app.post("/accuse")
async def make_accusation(payload: dict):
    return accuse(
        game_id=payload.get("game_id"),
        suspect_id=payload.get("suspect_id")
    )


@app.get("/game/{game_id}")
async def get_game_state(game_id: str):
    game = get_game(game_id)
    suspects = get_suspects(game_id)
    return {"game": game, "suspects": suspects}