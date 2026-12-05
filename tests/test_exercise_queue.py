"""
Check ExerciseQueue.

- Dealing every exercise exactly once per round.
- Reshuffling and continuing when the deck runs out.
- Using random shuffle to rebuild the deck.
- Raising an error when the queue has no exercises.
- Counting remaining exercises.
"""

import random

import pytest

from french_verb_trainer.models.exercise import Exercise
from french_verb_trainer.models.verb import Verb
from french_verb_trainer.services.exercise_queue import ExerciseQueue


@pytest.fixture
def exercises():
    """Two exercises over one verb."""
    verb = Verb(
        infinitive='parler',
        conjugations={
            'active': {
                'Présent': {
                    'je': 'parle',
                    'tu': 'parles',
                },
            },
        },
    )
    return [
        Exercise(verb=verb, voice='active', tense='Présent', subject='je'),
        Exercise(verb=verb, voice='active', tense='Présent', subject='tu'),
    ]


def test_next_exercise_deals_every_exercise_once(exercises):
    queue = ExerciseQueue(exercises)
    dealt = [queue.next_exercise() for _ in exercises]

    assert {id(item) for item in dealt} == {id(item) for item in exercises}


def test_next_exercise_reshuffles_when_empty(exercises):
    queue = ExerciseQueue(exercises)

    for _ in exercises:
        queue.next_exercise()

    assert queue.remaining == 0

    queue.next_exercise()

    assert queue.remaining == len(exercises) - 1


def test_next_exercise_shuffles_new_deck(exercises, monkeypatch):
    calls = []
    original_shuffle = random.shuffle

    def shuffle_spy(seq):
        calls.append(len(seq))
        original_shuffle(seq)

    monkeypatch.setattr(random, 'shuffle', shuffle_spy)

    queue = ExerciseQueue(exercises)
    calls.clear()

    for _ in exercises:
        queue.next_exercise()

    queue.next_exercise()

    assert calls == [len(exercises)]


def test_remaining_reflects_deck_size(exercises):
    queue = ExerciseQueue(exercises)

    assert queue.remaining == 2

    queue.next_exercise()

    assert queue.remaining == 1


def test_next_exercise_raises_error_when_empty():
    queue = ExerciseQueue([])

    with pytest.raises(ValueError, match=r'No exercises available\.'):
        queue.next_exercise()
