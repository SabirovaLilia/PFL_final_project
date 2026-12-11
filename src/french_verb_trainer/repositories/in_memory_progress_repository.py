"""In-memory progress repository stub."""

from french_verb_trainer.models.exercise_result import ExerciseResult


class InMemoryProgressRepository:
    """Stub progress repository keeping results in memory only."""

    def __init__(self) -> None:
        """Initialize with an empty results list."""
        self._results: list[ExerciseResult] = []

    def get_all_results(self) -> list[ExerciseResult]:
        """Return all recorded user results."""
        return list(self._results)

    def save_result(self, result: ExerciseResult) -> None:
        """Save a user's answer result."""
        self._results.append(result)
