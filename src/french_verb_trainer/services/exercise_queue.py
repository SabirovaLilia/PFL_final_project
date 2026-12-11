"""Exercise queue: a shuffled deck of exercises."""

import random

from french_verb_trainer.models.exercise import Exercise

# Number of other questions to wait before
# an incorrectly answered exercise returns to the deck.
# Real value comes from config.yaml.
DEFER_ROUNDS = 3


class ExerciseQueue:
    """A deck of exercises with progress-aware dealing."""

    def __init__(self, exercises: list[Exercise], defer_rounds: int = DEFER_ROUNDS) -> None:
        """Initialize the queue with a shuffled deck."""
        self._source = list(exercises)
        self._deck = list(exercises)
        random.shuffle(self._deck)
        self._deferred: list[tuple[Exercise, int]] = []
        self._defer_rounds = defer_rounds

    def next_exercise(self) -> Exercise:
        """Deal the next exercise; reshuffle when the deck runs out."""
        if not self._source and not self._deck and not self._deferred:
            raise ValueError('No exercises available.')
        if not self._deck and self._source:
            self._deck = self._source.copy()
            random.shuffle(self._deck)
        if not self._deck:
            pair = min(self._deferred, key=lambda item: item[1])
            self._deferred.remove(pair)
            self._decrement_deferrals()
            if pair[0] not in self._source:
                self._source.append(pair[0])
            return pair[0]
        exercise = self._deck.pop()
        self._decrement_deferrals()
        return exercise

    @property
    def remaining(self) -> int:
        """Return how many exercises are left in the deck."""
        return len(self._deck)

    def mark_correct(self, exercise: Exercise) -> None:
        """Exclude a correctly answered exercise from further dealing."""
        if exercise in self._deck:
            self._deck.remove(exercise)
        if exercise in self._source:
            self._source.remove(exercise)
        self._deferred = [pair for pair in self._deferred if pair[0] != exercise]

    def mark_incorrect(self, exercise: Exercise, defer_rounds: int | None = None) -> None:
        """Schedule an incorrectly answered exercise to return after some questions."""
        if exercise in self._source:
            self._source.remove(exercise)
        if exercise in self._deck:
            self._deck.remove(exercise)
        self._deferred = [pair for pair in self._deferred if pair[0] != exercise]
        rounds = defer_rounds if defer_rounds is not None else self._defer_rounds
        self._deferred.append((exercise, rounds))

    def _decrement_deferrals(self) -> None:
        """Count down deferrals and return matured exercises to the deck and source."""
        updated: list[tuple[Exercise, int]] = []
        for exercise, rounds_left in self._deferred:
            rounds_left -= 1
            if rounds_left <= 0:
                self._deck.append(exercise)
                if exercise not in self._source:
                    self._source.append(exercise)
            else:
                updated.append((exercise, rounds_left))
        self._deferred = updated
