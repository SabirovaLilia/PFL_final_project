"""
Check Verb class.

- Obtaining the correct form.
- Obtaining the form for another pronoun.
- Obtaining the form from another tense.
- Checking for an error when voice, tense, or subject is missing.
"""

import pytest

from french_verb_trainer.models.verb import Verb


@pytest.fixture
def verb():
    """Create a verb with several voices, tenses, and subjects."""
    return Verb(
        infinitive='parler',
        conjugations={
            'active': {
                'Présent': {
                    'je': 'parle',
                    'tu': 'parles',
                    'nous': 'parlons',
                },
                'Imparfait': {
                    'je': 'parlais',
                    'tu': 'parlais',
                    'nous': 'parlions',
                },
            },
            'passive': {
                'Présent': {
                    'je': 'suis parlé',
                    'tu': 'es parlé',
                },
            },
        },
    )


def test_get_form_returns_correct_form(verb):
    """Get the form for a known voice, tense, and subject."""
    assert verb.get_form('active', 'Présent', 'je') == 'parle'


def test_get_form_returns_correct_form_for_another_subject(verb):
    """Get the form for a different subject."""
    assert verb.get_form('active', 'Présent', 'nous') == 'parlons'


def test_get_form_returns_correct_form_for_another_tense(verb):
    """Get the form in a different tense."""
    assert verb.get_form('active', 'Imparfait', 'je') == 'parlais'


def test_get_form_raises_key_error_for_unknown_voice(verb):
    """Raise KeyError for an unknown voice."""
    with pytest.raises(KeyError):
        verb.get_form('unknown', 'Présent', 'je')


def test_get_form_raises_key_error_for_unknown_tense(verb):
    """Raise KeyError for an unknown tense."""
    with pytest.raises(KeyError):
        verb.get_form('active', 'Futur', 'je')


def test_get_form_raises_key_error_for_unknown_subject(verb):
    """Raise KeyError for an unknown subject."""
    with pytest.raises(KeyError):
        verb.get_form('active', 'Présent', 'ils')
