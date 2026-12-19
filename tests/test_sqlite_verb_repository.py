"""
Check SqliteVerbRepository.

- Loading verbs from the database.
- Mapping all person codes in a conjugation record.
"""

import sqlite3

import pytest

from french_verb_trainer.repositories.sqlite_verb_repository import SqliteVerbRepository


@pytest.fixture
def database_path(tmp_path):
    """Create a temporary database with the required tables."""
    path = tmp_path / 'verbs.db'

    with sqlite3.connect(path) as connection:
        connection.execute(
            """
            CREATE TABLE verbes (
                id INTEGER PRIMARY KEY,
                infinitif TEXT NOT NULL
            )
            """
        )
        connection.execute(
            """
            CREATE TABLE conjugaisons (
                id INTEGER PRIMARY KEY,
                verbe_id INTEGER NOT NULL,
                voix TEXT,
                mode TEXT,
                temps TEXT,
                personne TEXT,
                conjugaison TEXT
            )
            """
        )
        connection.execute(
            'INSERT INTO verbes (id, infinitif) VALUES (?, ?)',
            (1, 'parler'),
        )

    return path


def test_get_all_maps_all_person_codes(database_path):
    """Map every person code in conjugation records."""
    conjugations = [
        ('1sm;1sf', 'parle'),
        ('2sm;2sf', 'parles'),
        ('1pm;1pf', 'parlons'),
        ('2pm;2pf', 'parlez'),
    ]

    with sqlite3.connect(database_path) as connection:
        connection.executemany(
            """
            INSERT INTO conjugaisons (
                verbe_id, voix, mode, temps, personne, conjugaison
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            [(1, 'voix_active', 'indicatif', 'present', personne, form) for personne, form in conjugations],
        )

    repository = SqliteVerbRepository(database_path)
    verbs = repository.get_all()

    assert len(verbs) == 1
    assert verbs[0].infinitive == 'parler'
    assert verbs[0].conjugations == {
        'active': {
            'Présent': {
                'je': 'parle',
                'tu': 'parles',
                'nous': 'parlons',
                'vous': 'parlez',
            },
        },
    }


def test_get_all_preserves_different_gender_forms(database_path):
    """Preserve different masculine and feminine conjugation forms."""
    conjugations = [
        ('1sm', 'suis tombé'),
        ('1sf', 'suis tombée'),
    ]

    with sqlite3.connect(database_path) as connection:
        connection.executemany(
            """
            INSERT INTO conjugaisons (
                verbe_id, voix, mode, temps, personne, conjugaison
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            [(1, 'voix_active_etre', 'indicatif', 'passe_compose', personne, form) for personne, form in conjugations],
        )

    repository = SqliteVerbRepository(database_path)
    verbs = repository.get_all()

    assert len(verbs) == 1
    assert verbs[0].infinitive == 'parler'
    assert verbs[0].conjugations == {
        'active': {
            'Passé composé': {
                'je_m': 'suis tombé',
                'je_f': 'suis tombée',
            },
        },
    }
