"""Tasks creation and assignment."""

from french_verb_trainer.models.exercise import Exercise
from french_verb_trainer.models.verb import Verb
from french_verb_trainer.repositories.verb_repository import VerbRepository
from french_verb_trainer.services.exercise_queue import ExerciseQueue


class ExerciseService:
    """Conjugation exercises generator."""

    def __init__(self, repository: VerbRepository) -> None:
        """Initialize the service with a verb repository and build the exercise deck."""
        self.repository = repository
        all_exercises = self._build_all_exercises()
        if not all_exercises:
            raise ValueError('No exercises available.')
        self._queue = ExerciseQueue(all_exercises)

    def _build_all_exercises(self) -> list[Exercise]:
        """Create one exercise for every verb/voice/tense/subject combination."""
        exercises = []
        for verb in self.repository.get_all():
            exercises.extend(self._build_exercises_for_verb(verb))
        return exercises

    def _build_exercises_for_verb(self, verb: Verb) -> list[Exercise]:
        """Create exercises for one verb."""
        exercises = []
        for voice, tenses in verb.conjugations.items():
            for tense, subjects in tenses.items():
                for subject in subjects:
                    exercises.append(
                        Exercise(
                            verb=verb,
                            voice=voice,
                            tense=tense,
                            subject=subject,
                        )
                    )
        return exercises

    def generate_exercise(self) -> Exercise:
        """Deal the next exercise from the deck."""
        return self._queue.next_exercise()

    def remaining(self) -> int:
        """Return how many exercises are left in the deck."""
        return self._queue.remaining
