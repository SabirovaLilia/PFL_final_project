"""
Task class.

Сontains a specific question: which verb, which tense, which pronoun.
Also keeps the correct answer to compare with user's one.

For question example, "Conjugate parler in Présent for nous", where:
- "parler" is a verb,
- "Présent" is a tense,
- and "nous" is a pronoun.

The correct answer for the example is "parlons".
"""

from dataclasses import dataclass

from french_verb_trainer.models.verb import Verb


@dataclass
class Exercise:
    """Conjugation exercise representation."""

    verb: Verb
    voice: str
    tense: str
    subject: str

    @property
    def question(self) -> str:
        """Build a human-readable exercise question."""
        subject = self.subject

        if subject.endswith('_m'):
            subject = f'{subject[:-2]} (masculine)'
        elif subject.endswith('_f'):
            subject = f'{subject[:-2]} (feminine)'

        return f"Conjugate '{self.verb.infinitive}' in {self.tense} ({self.voice}) for '{subject}'."

    @property
    def answer_variants(self) -> list[str]:
        """Return all valid variants of the expected answer."""
        raw = self.verb.get_form(self.voice, self.tense, self.subject)
        return [variant.strip() for variant in raw.split(';')]

    @property
    def correct_answer(self) -> str:
        """Return the expected answer shown to the user."""
        return self.answer_variants[0]
