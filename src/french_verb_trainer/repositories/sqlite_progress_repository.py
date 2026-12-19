"""SQLite progress repository."""

import sqlite3
from contextlib import closing
from pathlib import Path

from french_verb_trainer.models.exercise import Exercise
from french_verb_trainer.models.exercise_result import ExerciseResult
from french_verb_trainer.repositories.progress_repository import ProgressRepository
from french_verb_trainer.repositories.verb_repository import VerbRepository


class SqliteProgressRepository(ProgressRepository):
    """Store and retrieve user exercise progress."""

    def __init__(self, db_path: Path, verb_repository: VerbRepository) -> None:
        """Initialize the repository."""
        self._db_path = db_path
        self._verbs_by_name = {v.infinitive: v for v in verb_repository.get_all()}
        self._init_db()

    def _init_db(self) -> None:
        """Initialize the database."""
        with closing(sqlite3.connect(self._db_path)) as conn:
            with conn:
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS exercise_results (
                        infinitive TEXT NOT NULL,
                        voice TEXT NOT NULL,
                        tense TEXT NOT NULL,
                        subject TEXT NOT NULL,
                        is_correct INTEGER NOT NULL
                    )
                """)

    def save_result(self, result: ExerciseResult) -> None:
        """Save one exercise result to the progress database."""
        with closing(sqlite3.connect(self._db_path)) as conn:
            with conn:
                conn.execute(
                    'INSERT INTO exercise_results (infinitive, voice, tense, subject, is_correct) '
                    'VALUES (?, ?, ?, ?, ?)',
                    (
                        result.exercise.verb.infinitive,
                        result.exercise.voice,
                        result.exercise.tense,
                        result.exercise.subject,
                        1 if result.is_correct else 0,
                    ),
                )

    def get_all_results(self) -> list[ExerciseResult]:
        """Return all exercise results from the progress database."""
        with closing(sqlite3.connect(self._db_path)) as conn:
            with conn:
                cursor = conn.execute('SELECT infinitive, voice, tense, subject, is_correct FROM exercise_results')
                results = []
                for row in cursor.fetchall():
                    infinitive, voice, tense, subject, is_correct = row
                    verb = self._verbs_by_name.get(infinitive)
                    if verb:
                        exercise = Exercise(
                            verb=verb,
                            voice=voice,
                            tense=tense,
                            subject=subject,
                        )
                        results.append(ExerciseResult(exercise=exercise, is_correct=bool(is_correct)))
                return results
