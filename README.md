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
- **Answer Checking**: tolerant comparison of user answers (case-insensitive, leading/trailing whitespace ignored); when the dictionary gives several valid forms, any of them is accepted
- **Layered Architecture**: interface → services → repositories → models, with dependencies injected between layers
- **Extensible Verb Base**: verbs stored as dataclasses; the repository layer abstracts storage, allowing backends to be swapped later
- **Optional Console Logging**: session events are always written to `data/trainer.log`, while console logs can be switched on and off in the config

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
Académie française dictionary.

The database is not shipped with the repository. On the first run the
application checks whether `data/verbs.db` exists and, if it does not,
downloads the `verbs.db` asset from the `v0.5.0` release of that project
(about 390 MB, request timeout 60 s) and saves it there. An internet connection
is therefore required for the first launch; without one the application stops
with `Unable to download the database. Please check your internet connection.`
Later runs reuse the saved file and download nothing, so the trainer works
offline afterwards. The file is not tracked by git.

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

```text
Welcome to French Verb Trainer!

(Left in deck: 838860) Conjugate 'menuiser' in Présent (passive) for 'il'.
Your answer (or 'q' to quit): menuisere
Incorrect. Correct answer: est menuisé

(Left in deck: 838859) Conjugate 'minorer' in Subjonctif présent (active) for 'tu'.
Your answer (or 'q' to quit): minores
Correct!

(Left in deck: 838867) Conjugate 'désennuyer' in Futur simple (active) for 'ils'.
Your answer (or 'q' to quit): q
Goodbye!
```

`Left in deck` shows the size of the current deck: deferred exercises are not
counted while they wait to return, so the number can grow between questions.

A wrong answer is followed by the expected form; a correct one is acknowledged
and the exercise leaves the deck.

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

## Limitations

- **Tenses**: 8 tenses are trained — Présent, Imparfait, Futur simple, Passé
  simple, Passé composé, Subjonctif présent, Conditionnel présent, Impératif
  présent. Other tenses from the source dictionary are not used.
- **Voices**: active and passive only. The pronominal voice stored in the
  source (288k rows) is ignored.
- **Answer checking**: case-insensitive, leading and trailing spaces ignored,
  `’` equals `'`. Accents are required (`etait` ≠ `était`) and spaces inside
  compound forms matter (`étaient fêtées`); there is no partial credit.
  Where the dictionary lists several valid forms separated by `;`
  (`peux;puis`, `abimons;abîmons`), any of them is accepted, and the first
  one is shown as the reference answer.
- **Interface**: console only, `q` quits, progress is a single local profile in
  `data/user_progress.db`.
- **Deck size**: about 839,000 exercises — one per verb, voice, tense and
  subject combination found in the source dictionary.
- **Gendered forms**: where the masculine and feminine forms of je, tu, nous
  and vous differ (`suis allé` / `suis allée`), they are dealt as separate
  exercises labelled `je (masculine)` and `je (feminine)`.
- **Deployment**: containerization is not required for this project, as agreed
  with the teacher. The application is a local console tool with no external
  services to run alongside it, so it is started with `uv` as described above;
  there is no Dockerfile and no Docker Compose file.

## Testing

```bash
uv run pytest
```

## Pre-commit

Pre-commit runs code checks automatically before each commit: Ruff lint and
format, pytest, and basic file hygiene (trailing whitespace, end of files,
yaml/toml validity, large added files, merge conflict markers, line endings,
private keys).

After cloning the repository, run:

```bash
uv tool install pre-commit==4.7.0
pre-commit install
pre-commit run --all-files
```

## Architecture

The application follows a layered architecture: Interface (package `gui`,
console prototype) → Services (exercise generation, answer checking) →
Repositories (verb storage and user progress) → Models (`Verb`, `Exercise`, `ExerciseResult`
dataclasses).

Project layout:

```text
.
├── .github/
│   └── workflows/
│       └── checks.yml           # CI: ruff, pytest and PR-content checks
├── data/                        # .gitkeep is tracked; runtime DB/log files are ignored
│   └── .gitkeep
├── src/french_verb_trainer/
│   ├── __init__.py
│   ├── gui/
│   │   ├── __init__.py
│   │   └── temp_interface.py    # console interface (prototype)
│   ├── models/
│   │   ├── __init__.py
│   │   ├── verb.py              # Verb dataclass and its conjugated forms
│   │   ├── exercise.py          # Exercise dataclass: question and answers
│   │   ├── exercise_result.py   # user's answer with a correctness flag
│   │   └── user.py              # placeholder for future user statistics
│   ├── repositories/
│   │   ├── __init__.py
│   │   ├── verb_repository.py                  # verb storage protocol
│   │   ├── sqlite_verb_repository.py           # verbs from verbs.db
│   │   ├── progress_repository.py              # progress storage protocol
│   │   ├── sqlite_progress_repository.py       # progress in SQLite
│   │   └── in_memory_progress_repository.py    # in-memory progress stub
│   ├── services/
│   │   ├── __init__.py
│   │   ├── exercise_service.py  # builds and deals exercises, saves progress
│   │   ├── exercise_queue.py    # shuffled deck, exclusions and deferrals
│   │   └── answer_checker.py    # answer normalization and comparison
│   ├── config.py                # reads defer_rounds and console_logs
│   ├── data_loader.py           # downloads verbs.db on first run
│   ├── logging_config.py        # file logging and optional console logging
│   └── main.py                  # entry point, wires the layers together
├── tests/
│   ├── __init__.py
│   ├── test_answer_checker.py
│   ├── test_data_loader.py
│   ├── test_exercise_queue.py
│   ├── test_exercise_service.py
│   ├── test_sqlite_progress_repository.py
│   ├── test_sqlite_verb_repository.py
│   └── test_verb.py
├── .gitignore                   # ignores caches, venv, IDE files, databases, logs, build artifacts and .env
├── .pre-commit-config.yaml      # ruff, pytest and file hygiene hooks
├── config.yaml                  # defer_rounds and console_logs
├── pyproject.toml               # project metadata, dependencies, package discovery, ruff config and dev dependencies
├── README.md                    # project documentation
└── uv.lock                      # locked dependency versions
```

```
Runtime files created on first run and ignored by git:
  data/verbs.db
  data/user_progress.db
  data/trainer.log
 ```

## AI Tools

AI tools were used as supporting tools during the development of this project. We used Qwen3.7-Plus available through [Qwen](https://chat.qwen.ai/), DeepSeek-V4.1-Flash available through [DeepSeek](https://chat.deepseek.com/), Gemini 4 Hydrogen available through [Gemini](https://gemini.google.com/), and GPT-5.6 Luna available through [ChatGPT](https://chatgpt.com/) for:

- Additional code review and suggestions for possible improvements.
- Generating individual pieces of code based on detailed prompts.
- Getting advice on implementation approaches and solving development problems.

The generated code and suggestions were reviewed by the team and adapted to the project when needed.

## Makefile

The project includes a `Makefile` with commands for common development tasks. The commands use `uv` to manage the project environment and run tools.

- `make init` — installs the project dependencies and sets up pre-commit hooks.
- `make sync` — installs all dependencies, including development dependencies.
- `make test` — runs the test suite with pytest.
- `make lint` — runs Ruff and automatically fixes issues where possible.
- `make format` — formats the code using Ruff.
- `make check` — checks code style, checks formatting without changing files, and runs the tests.
- `make run` — starts the application.

**Note:** The Makefile has not been tested by the team. All team members use Windows, so these commands have not been verified in our development environments.

## Contributors

- Doroshina Aleksandra ([github.com/DoroshinaAleksandra](https://github.com/DoroshinaAleksandra))
- Evgrafova Anna ([github.com/Evgraff2005](https://github.com/Evgraff2005))
- Sabirova Lilia ([github.com/SabirovaLilia](https://github.com/SabirovaLilia))
