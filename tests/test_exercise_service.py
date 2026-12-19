"""
Check ExerciseService.

- Generating an exercise with an available verb.
- Generating an exercise with a valid conjugation combination and answer.
- Checking for an error when no exercises are available.
- Checking for an error when no verbs are available.
- Checking for an error when no conjugations are available.
"""

import pytest

from french_verb_trainer.models.exercise import Exercise
from french_verb_trainer.models.exercise_result import ExerciseResult
from french_verb_trainer.models.verb import Verb
from french_verb_trainer.services.exercise_service import ExerciseService


class FakeVerbRepository:
    """Fake verb repository for testing."""

    def __init__(self, verbs):
        """Initialize the fake repository."""
        self.verbs = verbs

    def get_all(self):
        """Return the fake verbs."""
        return self.verbs


@pytest.fixture
def verb():
    """Create a verb with active and passive conjugations."""
    return Verb(
        infinitive='parler',
        conjugations={
            'active': {
                'Présent': {
                    'je': 'parle',
                    'tu': 'parles',
                    'nous': 'parlons',
                },
                'Imparfait': {
                    'je': 'parlais',
                    'tu': 'parlais',
                },
            },
            'passive': {
                'Présent': {
                    'je': 'suis parlé',
                },
            },
        },
    )


@pytest.fixture
def service(verb):
    """Create an ExerciseService over the fake repository."""
    repository = FakeVerbRepository([verb])
    return ExerciseService(repository)


def test_generate_exercise_returns_exercise(service, verb):
    """Generate an exercise over the available verb."""
    exercise = service.generate_exercise()

    assert exercise.verb == verb


def test_generate_exercise_uses_valid_combination(service, verb):
    """Generate an exercise with a valid conjugation and its correct answer."""
    exercise = service.generate_exercise()

    available_forms = verb.conjugations

    assert exercise.voice in available_forms
    assert exercise.tense in available_forms[exercise.voice]
    assert exercise.subject in available_forms[exercise.voice][exercise.tense]

    expected_answer = available_forms[exercise.voice][exercise.tense][exercise.subject]

    assert exercise.correct_answer == expected_answer


def test_raises_error_when_no_verbs():
    """Raise an error when the repository is empty."""
    repository = FakeVerbRepository([])

    with pytest.raises(ValueError, match=r'No exercises available\.'):
        ExerciseService(repository)


@pytest.mark.parametrize(
    'conjugations',
    [
        {'active': {}},
        {'active': {'Présent': {}}},
    ],
)
def test_raises_error_when_no_exercises(conjugations):
    """Raise an error when conjugations contain no available forms."""
    verb = Verb(
        infinitive='parler',
        conjugations=conjugations,
    )
    repository = FakeVerbRepository([verb])

    with pytest.raises(ValueError, match=r'No exercises available\.'):
        ExerciseService(repository)


class FakeProgressRepository:
    """Fake progress repository for testing."""

    def __init__(self, results=None):
        """Initialize the fake repository."""
        self.results = results or []

    def get_all_results(self):
        """Return the fake saved results."""
        return self.results

    def save_result(self, result):
        """Append the result to the fake storage."""
        self.results.append(result)


def test_load_progress_excludes_correct_answers(verb):
    """Exclude correctly answered exercises from generation."""
    correct = Exercise(
        verb=verb,
        voice='active',
        tense='Présent',
        subject='je',
    )
    repository = FakeVerbRepository([verb])
    progress = FakeProgressRepository([ExerciseResult(exercise=correct, is_correct=True)])
    service = ExerciseService(repository, progress_repository=progress)

    exercises = [service.generate_exercise() for _ in range(3)]

    assert all(id(item) != id(correct) for item in exercises)


def test_report_answer_saves_result(service, verb):
    """Save a reported answer in the progress repository."""
    exercise = service.generate_exercise()

    service.report_answer(exercise, is_correct=True)

    saved = service.progress_repository.get_all_results()
    assert len(saved) == 1
    assert saved[0].exercise == exercise
    assert saved[0].is_correct is True


def test_answer_variants_split_dictionary_forms():
    """Expose every variant given by the dictionary and show the first one."""
    verb = Verb(
        infinitive='abimer',
        conjugations={'active': {'Présent': {'nous': 'abimons;abîmons'}}},
    )
    exercise = Exercise(verb=verb, voice='active', tense='Présent', subject='nous')

    assert exercise.answer_variants == ['abimons', 'abîmons']
    assert exercise.correct_answer == 'abimons'
