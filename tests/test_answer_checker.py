"""
Check.

- Identical answers are considered correct.
- Answers with different cases are considered the same.
- Extra spaces at the beginning and end do not affect the result.
- An incorrect answer is considered incorrect.
- French apostrophes of different types are normalized in the same way.
"""

import pytest

from french_verb_trainer.services.answer_checker import AnswerChecker


@pytest.fixture
def checker():
    """Create a fresh AnswerChecker."""
    return AnswerChecker()


@pytest.mark.parametrize(
    ('user_answer', 'correct_answers', 'expected'),
    [
        ('parle', ['parle'], True),
        ('PARLE', ['parle'], True),
        ('  parle  ', ['parle'], True),
        ("j'aime", ['j’aime'], True),
        ('parles', ['parle'], False),
        ('', ['parle'], False),
        ('abimons', ['abimons', 'abîmons'], True),
        ('abîmons', ['abimons', 'abîmons'], True),
        ('abimerais', ['abimerais', 'abîmerais'], True),
        ('abîmerais', ['abimerais', 'abîmerais'], True),
        ('abimons;abîmons', ['abimons', 'abîmons'], False),
    ],
)
def test_check_answer(checker, user_answer, correct_answers, expected):
    """Check user answers against every valid variant."""
    assert checker.check(user_answer, correct_answers) is expected
