import sqlite3
from contextlib import closing
from pathlib import Path

from french_verb_trainer.models.verb import Verb
from french_verb_trainer.repositories.verb_repository import VerbRepository

PERSON_MAP = {
    '1sm': 'je_m',
    '1sf': 'je_f',
    '2sm': 'tu_m',
    '2sf': 'tu_f',
    '3sm': 'il',
    '3sf': 'elle',
    '1pm': 'nous_m',
    '1pf': 'nous_f',
    '2pm': 'vous_m',
    '2pf': 'vous_f',
    '3pm': 'ils',
    '3pf': 'elles',
}

TIME_MAP = {
    ('indicatif', 'present'): 'Présent',
    ('indicatif', 'imparfait'): 'Imparfait',
    ('indicatif', 'futur_simple'): 'Futur simple',
    ('indicatif', 'passe_simple'): 'Passé simple',
    ('indicatif', 'passe_compose'): 'Passé composé',
    ('subjonctif', 'present'): 'Subjonctif présent',
    ('conditionnel', 'present'): 'Conditionnel présent',
    ('imperatif', 'present'): 'Impératif présent',
}

VOICE_NORMALIZER = {
    'voix_active_avoir': 'active',
    'voix_active_etre': 'active',
    'voix_active': 'active',
    'voix_passive': 'passive',
}


class SqliteVerbRepository(VerbRepository):
    """Interface for accessing verb data."""

    def __init__(self, db_path: Path | None = None) -> None:
        """Initialize the repository."""
        self._db_path = db_path or Path('data/verbs.db')

    def get_all(self) -> list[Verb]:
        """Return all available verbs."""
        query = """
            SELECT
                v.id,
                v.infinitif,
                c.voix,
                c.mode,
                c.temps,
                c.personne,
                c.conjugaison
            FROM verbes AS v
            LEFT JOIN conjugaisons AS c ON c.verbe_id = v.id
            ORDER BY v.id
        """

        verbs_by_id = {}

        with closing(sqlite3.connect(self._db_path)) as conn:
            cursor = conn.cursor()
            cursor.execute(query)

            for verb_id, infinitif, voix, mode, temps, personne, form in cursor.fetchall():
                if verb_id not in verbs_by_id:
                    verbs_by_id[verb_id] = Verb(
                        infinitive=infinitif,
                        conjugations={},
                    )

                if voix is None:
                    continue

                normalized_voice = VOICE_NORMALIZER.get(voix)
                if not normalized_voice:
                    continue

                time_name = TIME_MAP.get((mode, temps))
                if not time_name:
                    continue

                conjugations = verbs_by_id[verb_id].conjugations
                conjugations.setdefault(normalized_voice, {})
                conjugations[normalized_voice].setdefault(time_name, {})

                for person_key in personne.split(';'):
                    subject = PERSON_MAP.get(person_key)
                    if subject:
                        conjugations[normalized_voice][time_name][subject] = form

        for verb in verbs_by_id.values():
            for voice, tenses in verb.conjugations.items():
                for tense, subjects in tenses.items():
                    for base in ('je', 'tu', 'nous', 'vous'):
                        m_key = f'{base}_m'
                        f_key = f'{base}_f'
                        if m_key in subjects and f_key in subjects:
                            if subjects[m_key] == subjects[f_key]:
                                subjects[base] = subjects[m_key]
                                del subjects[m_key]
                                del subjects[f_key]

        return list(verbs_by_id.values())
