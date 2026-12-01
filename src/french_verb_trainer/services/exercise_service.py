"""Tasks creation and assignment."""

import random

from french_verb_trainer.models.exercise import Exercise
from french_verb_trainer.repositories.verb_repository import VerbRepository


class ExerciseService:
    """Conjugation exercises generator."""

    def __init__(self, repository: VerbRepository) -> None:
        """Initialize the service with a verb repository."""
        self.repository = repository

    def generate_exercise(self) -> Exercise:
        """Create a random conjugation exercise."""
        all_verbs = self.repository.get_all()

        if not all_verbs:
            raise ValueError('No verbs available.')

        verbs = [verb for verb in all_verbs if verb.conjugations]

        if not verbs:
            raise ValueError(f'No conjugations available for {all_verbs[0].infinitive}.')

        verb = random.choice(verbs)

        voice = random.choice(list(verb.conjugations.keys()))
        tense = random.choice(list(verb.conjugations[voice].keys()))
        subject = random.choice(list(verb.conjugations[voice][tense].keys()))

        return Exercise(
            verb=verb,
            voice=voice,
            tense=tense,
            subject=subject,
        )
