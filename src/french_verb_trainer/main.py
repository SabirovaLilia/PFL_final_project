"""Entry point for the trainer."""

import logging
import sqlite3
from pathlib import Path

from french_verb_trainer.config import load_console_logs, load_defer_rounds
from french_verb_trainer.data_loader import load_database
from french_verb_trainer.gui.temp_interface import ConsoleInterface
from french_verb_trainer.logging_config import setup_logging
from french_verb_trainer.repositories.sqlite_progress_repository import SqliteProgressRepository
from french_verb_trainer.repositories.sqlite_verb_repository import SqliteVerbRepository
from french_verb_trainer.services.answer_checker import AnswerChecker
from french_verb_trainer.services.exercise_service import ExerciseService

logger = logging.getLogger(__name__)


def main() -> None:
    """Run the trainer console application."""
    setup_logging(console_logs=load_console_logs())
    db_path = Path(__file__).parent.parent.parent / 'data' / 'verbs.db'

    try:
        load_database(db_path)
    except RuntimeError:
        logger.exception('Failed to download the database.')
        print('Unable to download the database. Please check your internet connection.')
        return
    except OSError:
        logger.exception('Failed to save or access the database file.')
        print('Unable to save or access the database file.')
        return

    try:
        repository = SqliteVerbRepository(db_path)
        progress_db_path = Path(__file__).parent.parent.parent / 'data' / 'user_progress.db'
        progress_repository = SqliteProgressRepository(progress_db_path, repository)
        exercise_service = ExerciseService(
            repository,
            progress_repository=progress_repository,
            defer_rounds=load_defer_rounds(),
        )
    except sqlite3.Error:
        logger.exception('Failed to read the database.')
        print('The database is damaged or has an invalid format.')
        return
    except ValueError:
        logger.exception('No exercises are available.')
        print('No exercises are available. Please check the database.')
        return
    except OSError:
        logger.exception('Failed to access the database file.')
        print('Unable to access the database file.')
        return

    answer_checker = AnswerChecker()

    interface = ConsoleInterface(
        exercise_service=exercise_service,
        answer_checker=answer_checker,
    )

    try:
        interface.run()
    except (KeyboardInterrupt, EOFError):
        logger.info('Training session interrupted by user.')
        print('\nGoodbye!')


if __name__ == '__main__':
    main()
