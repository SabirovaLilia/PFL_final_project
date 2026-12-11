"""Application configuration."""

from pathlib import Path

import yaml

CONFIG_PATH = Path(__file__).parent.parent.parent / 'config.yaml'


def load_defer_rounds() -> int:
    """Read the defer rounds setting from config.yaml."""
    with open(CONFIG_PATH, encoding='utf-8') as file:
        config = yaml.safe_load(file)
    return int(config['defer_rounds'])
