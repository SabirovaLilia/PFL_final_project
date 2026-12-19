"""Tasks creation and assignment."""

from french_verb_trainer.models.exercise import Exercise
from french_verb_trainer.models.exercise_result import ExerciseResult
from french_verb_trainer.models.verb import Verb
from french_verb_trainer.repositories.in_memory_progress_repository import InMemoryProgressRepository
from french_verb_trainer.repositories.progress_repository import ProgressRepository
from french_verb_trainer.repositories.verb_repository import VerbRepository
from french_verb_trainer.services.exercise_queue import DEFER_ROUNDS, ExerciseQueue


class ExerciseService:
    """Conjugation exercises generator."""

    def __init__(
        self,
        repository: VerbRepository,
        progress_repository: ProgressRepository | None = None,
        defer_rounds: int = DEFER_ROUNDS,
    ) -> None:
        """Initialize the service with verb and progress repositories."""
        self.repository = repository
        self.progress_repository = progress_repository or InMemoryProgressRepository()
        all_exercises = self._build_all_exercises()
        if not all_exercises:
            raise ValueError('No exercises available.')
        self._queue = ExerciseQueue(all_exercises, defer_rounds=defer_rounds)
        self._load_progress()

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

    def _load_progress(self) -> None:
        """Apply saved user progress to the deck."""
        for result in self.progress_repository.get_all_results():
            if result.is_correct:
                self._queue.mark_correct(result.exercise)
            else:
                self._queue.mark_incorrect(result.exercise)

    def report_answer(self, exercise: Exercise, is_correct: bool) -> None:
        """Feed a user's answer back to the queue and the progress repository."""
        self.progress_repository.save_result(ExerciseResult(exercise=exercise, is_correct=is_correct))
        if is_correct:
            self._queue.mark_correct(exercise)
        else:
            self._queue.mark_incorrect(exercise)
