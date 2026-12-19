"""Check SqliteProgressRepository.

- Creating database, saving and retrieving result;
- Checking for an error when empty database returns nothing;
- Checking for skipping unknown verbs when loading saved progress.
"""

import sqlite3
from contextlib import closing

import pytest

from french_verb_trainer.models.exercise import Exercise
from french_verb_trainer.models.exercise_result import ExerciseResult
from french_verb_trainer.models.verb import Verb
from french_verb_trainer.repositories.sqlite_progress_repository import SqliteProgressRepository
from french_verb_trainer.repositories.sqlite_verb_repository import SqliteVerbRepository


@pytest.fixture
def repository(tmp_path):
    """Create a fake progress repository."""
    path = tmp_path / 'progress.db'

    with closing(sqlite3.connect(path)) as conn:
        with conn:
            conn.execute('CREATE TABLE verbes (id INTEGER PRIMARY KEY, infinitif TEXT NOT NULL)')
            conn.execute(
                """
                CREATE TABLE conjugaisons (
                    id INTEGER PRIMARY KEY,
                    verbe_id INTEGER,
                    voix TEXT,
                    mode TEXT,
                    temps TEXT,
                    personne TEXT,
                    conjugaison TEXT
                )
                """
            )
            conn.execute("INSERT INTO verbes VALUES (1, 'parler')")
            conn.execute(
                "INSERT INTO conjugaisons VALUES (1, 1, 'voix_active', 'indicatif', 'present', '1sm;1sf', 'parle')"
            )

    verb_repository = SqliteVerbRepository(path)
    return SqliteProgressRepository(path, verb_repository), path


def test_database_created_and_result_saved_and_loaded(repository):
    """Database is created, result is saved and can be retrieved."""
    repo, path = repository

    with closing(sqlite3.connect(path)) as conn:
        cursor = conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='exercise_results'")
        assert cursor.fetchone() is not None

    verb = Verb(infinitive='parler', conjugations={})
    exercise = Exercise(verb=verb, voice='active', tense='Présent', subject='je')

    repo.save_result(ExerciseResult(exercise=exercise, is_correct=True))

    results = repo.get_all_results()

    assert len(results) == 1
    assert results[0].exercise.verb.infinitive == 'parler'
    assert results[0].exercise.subject == 'je'
    assert results[0].is_correct is True


def test_empty_database_returns_nothing(repository):
    """Empty database returns empty list."""
    repo, _ = repository
    assert repo.get_all_results() == []


def test_unknown_verb_is_skipped(repository):
    """Skipping unknown verbs when loading saved progress."""
    repo, path = repository

    with closing(sqlite3.connect(path)) as conn:
        with conn:
            conn.execute(
                'INSERT INTO exercise_results (infinitive, voice, tense, subject, is_correct) VALUES (?, ?, ?, ?, ?)',
                ('inconnu', 'active', 'Présent', 'je', 1),
            )

    assert repo.get_all_results() == []
