"""
Check ExerciseQueue.

- Dealing every exercise exactly once per round.
- Reshuffling and continuing when the deck runs out.
- Using random shuffle to rebuild the deck.
- Raising an error when the queue has no exercises.
- Counting remaining exercises.
- Excluding correctly answered exercises.
- Returning incorrectly answered ones after deferral rounds.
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
    """Deal every exercise exactly once per round."""
    queue = ExerciseQueue(exercises)
    dealt = [queue.next_exercise() for _ in exercises]

    assert {id(item) for item in dealt} == {id(item) for item in exercises}


def test_next_exercise_reshuffles_when_empty(exercises):
    """Reshuffle the deck and continue when it runs out."""
    queue = ExerciseQueue(exercises)

    for _ in exercises:
        queue.next_exercise()

    assert queue.remaining == 0

    queue.next_exercise()

    assert queue.remaining == len(exercises) - 1


def test_next_exercise_shuffles_new_deck(exercises, monkeypatch):
    """Shuffle a new deck exactly once when rebuilding it."""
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
    """Report the number of remaining exercises."""
    queue = ExerciseQueue(exercises)

    assert queue.remaining == 2

    queue.next_exercise()

    assert queue.remaining == 1


def test_next_exercise_raises_error_when_empty():
    """Raise an error when the queue has no exercises."""
    queue = ExerciseQueue([])

    with pytest.raises(ValueError, match=r'No exercises available\.'):
        queue.next_exercise()


def _four_exercises():
    """Four exercises over one verb."""
    verb = Verb(
        infinitive='parler',
        conjugations={
            'active': {
                'Présent': {
                    'je': 'parle',
                    'tu': 'parles',
                    'il': 'parle',
                    'nous': 'parlons',
                },
            },
        },
    )
    return [
        Exercise(verb=verb, voice='active', tense='Présent', subject='je'),
        Exercise(verb=verb, voice='active', tense='Présent', subject='tu'),
        Exercise(verb=verb, voice='active', tense='Présent', subject='il'),
        Exercise(verb=verb, voice='active', tense='Présent', subject='nous'),
    ]


def test_mark_correct_excludes_exercise(exercises):
    """Exclude correctly answered exercises from the queue."""
    queue = ExerciseQueue(exercises)
    first = queue.next_exercise()
    rest = [item for item in exercises if id(item) != id(first)]

    queue.mark_correct(first)
    second = queue.next_exercise()
    third = queue.next_exercise()

    assert id(second) == id(rest[0])
    assert id(third) == id(rest[0])

    queue.mark_correct(rest[0])
    with pytest.raises(ValueError, match=r'No exercises available\.'):
        queue.next_exercise()


def test_mark_incorrect_returns_after_defer_rounds():
    """Return incorrectly answered exercises after deferral rounds."""
    all_exercises = _four_exercises()
    queue = ExerciseQueue(all_exercises)
    first_two = [queue.next_exercise() for _ in range(2)]
    wrong = first_two[0]
    other = first_two[1]
    dealt_ids = {id(wrong), id(other)}
    untouched = [item for item in all_exercises if id(item) not in dealt_ids]

    queue.mark_incorrect(wrong, defer_rounds=1)
    queue.mark_correct(other)

    first_call = queue.next_exercise()
    second_call = queue.next_exercise()
    third_call = queue.next_exercise()

    assert id(first_call) in {id(item) for item in untouched}
    assert id(second_call) == id(wrong)
    assert id(third_call) in {id(item) for item in untouched}
    assert id(first_call) != id(third_call)
