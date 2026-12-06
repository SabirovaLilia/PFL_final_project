"""
User's answer result.

Keeps the exercise itself and whether the user answered correctly.
Used to store user progress and to decide which exercises
come back to the deck and which are excluded.
"""

from dataclasses import dataclass

from french_verb_trainer.models.exercise import Exercise


@dataclass
class ExerciseResult:
    """A user's answer to a specific exercise."""

    exercise: Exercise
    is_correct: bool
