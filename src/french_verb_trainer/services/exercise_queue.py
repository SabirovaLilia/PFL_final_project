"""Exercise queue: a shuffled deck of exercises."""

import random

from french_verb_trainer.models.exercise import Exercise


class ExerciseQueue:
    """A deck of exercises: shuffled once, dealt without repeats."""

    def __init__(self, exercises: list[Exercise]) -> None:
        """Initialize the queue with a shuffled deck."""
        self._source = list(exercises)
        self._deck = list(exercises)
        random.shuffle(self._deck)

    def next_exercise(self) -> Exercise:
        """Deal the next exercise; reshuffle when the deck runs out."""
        if not self._source:
            raise ValueError('No exercises available.')
        if not self._deck:
            self._deck = self._source.copy()
            random.shuffle(self._deck)
        return self._deck.pop()

    @property
    def remaining(self) -> int:
        """Return how many exercises are left in the deck."""
        return len(self._deck)
