import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

LOG_PATH = Path(__file__).parent.parent.parent / 'data' / 'trainer.log'

LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
DATE_FORMAT = '%Y-%m-%d %H:%M:%S'


def setup_logging(console_logs: bool = True) -> None:
    """Configure file logging and optional console logging."""
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)

    formatter = logging.Formatter(
        fmt=LOG_FORMAT,
        datefmt=DATE_FORMAT,
    )

    root = logging.getLogger()
    root.setLevel(logging.INFO)

    # Удаляем предыдущие обработчики,
    # чтобы не дублировать записи при повторной настройке.
    for handler in root.handlers[:]:
        root.removeHandler(handler)
        handler.close()

    file_handler = RotatingFileHandler(
        LOG_PATH,
        maxBytes=1_000_000,
        backupCount=3,
        encoding='utf-8',
    )

    file_handler.setFormatter(formatter)
    root.addHandler(file_handler)

    if console_logs:
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        root.addHandler(console_handler)
