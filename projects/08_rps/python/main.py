"""Python version of VeyroPages 08 — Rock, Paper, Scissors simulation."""

import os
from enum import Enum


class Move(Enum):
    Rock = 0
    Paper = 1
    Scissors = 2


class Outcome(Enum):
    Win = 0
    Lose = 1
    Draw = 2


def move_from(n):
    match n % 3:
        case 0:
            return Move.Rock
        case 1:
            return Move.Paper
        case _:
            return Move.Scissors


def outcome(a, b):
    if a == b:
        return Outcome.Draw
    match a:
        case Move.Rock:
            match b:
                case Move.Scissors:
                    return Outcome.Win
                case _:
                    return Outcome.Lose
        case Move.Paper:
            match b:
                case Move.Rock:
                    return Outcome.Win
                case _:
                    return Outcome.Lose
        case Move.Scissors:
            match b:
                case Move.Paper:
                    return Outcome.Win
                case _:
                    return Outcome.Lose


n = int(os.environ.get("N", "300"))
seed = 11
wins = 0
losses = 0
draws = 0

for i in range(0, n):
    seed = (seed * 31337 + 123) % 1000003
    a = move_from(i)
    b = move_from(seed)
    result = outcome(a, b)
    if result == Outcome.Win:
        wins += 1
    elif result == Outcome.Lose:
        losses += 1
    else:
        draws += 1

print(
    f"rounds={n} wins={wins} losses={losses} draws={draws} score={wins - losses}"
)
