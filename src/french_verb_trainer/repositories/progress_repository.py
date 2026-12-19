"""Progress repository interface."""

from typing import Protocol

from french_verb_trainer.models.exercise_result import ExerciseResult


class ProgressRepository(Protocol):
    """Interface for accessing user progress."""

    def get_all_results(self) -> list[ExerciseResult]:
        """Return all recorded user results."""
        ...

    def save_result(self, result: ExerciseResult) -> None:
        """Save a user's answer result."""
        ...
