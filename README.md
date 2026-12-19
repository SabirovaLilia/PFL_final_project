# French Verb Trainer

This program is a French verb conjugation trainer.
Language learners need regular practice with verb forms, which are one of the
most error-prone parts of French grammar. The application deals exercises
from a shuffled deck without repeats and adapts to the user's mistakes:
correctly answered questions are excluded, incorrectly answered ones come
back after a configurable number of other questions. The current prototype
uses a console interface; a graphical interface is planned.

## Key Features

- **Deck-Based Dealing**: all possible exercises are shuffled into a deck and dealt one by one without repeats; the deck reshuffles when exhausted
- **Mistake-Aware Dealing**: correctly answered exercises are excluded from further dealing; incorrectly answered ones return after a number of other questions (configurable)
- **Tense and Subject Variety**: exercises cover combinations of voice, tense, and subject pronouns
- **Answer Checking**: tolerant comparison of user answers (case-insensitive, leading/trailing whitespace ignored)
- **Layered Architecture**: interface → services → repositories → models, with dependencies injected between layers
- **Extensible Verb Base**: verbs stored as dataclasses; the repository layer abstracts storage, allowing backends to be swapped later
- **Optional Console Logging**: session events are always written to `data/trainer.log`, while console output can be switched on and off in the config

## Installation

1. Clone the repository:

   ```bash
   git clone https://github.com/SabirovaLilia/PFL_final_project.git
   cd PFL_final_project
   ```

2. Install [uv](https://docs.astral.sh/uv/) and sync dependencies
   (Python 3.13+ required):

   ```bash
   uv sync --locked
   ```

## Data Source

Verb data comes from the
[`verbe-conjugaison-academie-francaise`](https://github.com/ShingZhanho/verbe-conjugaison-academie-francaise)
project — a dataset of 6,358 French verbs parsed from the 9th edition of the
Académie française dictionary. On the first run the application downloads the
`verbs.db` asset from the `v0.5.0` release of that project and saves it as
`data/verbs.db` (about 370 MB). The file is not tracked by git and is reused on
later runs without downloading again.

Your own results are stored locally in `data/user_progress.db`: every answer is
recorded there, and on the next run correctly answered exercises remain excluded
from the deck. Delete that file to start from scratch.

## Usage

Run the trainer:

```bash
uv run python -m french_verb_trainer.main
```

The application presents a verb conjugation exercise.
Type your answer and press Enter to continue, or type `q` to quit.

Session logs are written to `data/trainer.log`. They are not shown in the
console by default; set `console_logs: true` in `config.yaml` to see them
alongside the exercises. Progress is kept separately in `data/user_progress.db`.

## Configuration

Behaviour is configured in `config.yaml` at the project root:

```yaml
# Number of other questions to wait before an incorrectly
# answered exercise returns to the deck.
defer_rounds: 3

# Show application logs in the console while exercises are dealt.
# The log file data/trainer.log is written regardless of this setting.
console_logs: false
```

Change the values and restart the application — no code changes needed.

`defer_rounds` controls how many other questions an incorrectly answered
exercise waits before it returns to the deck.

`console_logs` controls only the console output: the log file
`data/trainer.log` is written in either case. Entries from previous runs are
kept, so the file accumulates as a rolling journal rather than starting over on
each run. It is rotated at 1 MB with three backups (`trainer.log.1` –
`trainer.log.3`), which keeps the total size on disk around 4 MB.

## Testing

```bash
uv run pytest
```

## Pre-commit

Pre-commit runs code checks automatically before each commit: Ruff lint and
format, pytest, and basic file hygiene (trailing whitespace, end of files,
yaml/toml validity, merge conflict markers, private keys).

After cloning the repository, run:

```bash
uv tool install pre-commit==4.7.0
pre-commit install
pre-commit run --all-files
```

## Architecture

The application follows a layered architecture: Interface (package `gui`,
console prototype) → Services (exercise generation, answer checking) →
Repositories (verb storage) → Models (`Verb`, `Exercise` dataclasses).

## Contributors

- Doroshina Aleksandra ([github.com/DoroshinaAleksandra](https://github.com/DoroshinaAleksandra))
- Evgrafova Anna ([github.com/Evgraff2005](https://github.com/Evgraff2005))
- Sabirova Lilia ([github.com/SabirovaLilia](https://github.com/SabirovaLilia))
