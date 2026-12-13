"""Check data_loader."""

from unittest.mock import Mock

import pytest
import requests

from french_verb_trainer.data_loader import load_database


@pytest.fixture
def database_path(tmp_path):
    """Return a path for the test database file."""
    return tmp_path / 'verbs.db'


@pytest.fixture
def mock_requests_get(monkeypatch):
    """Create a fake request."""
    fake_response = Mock()
    fake_response.content = b'fake database content'
    fake_response.raise_for_status = Mock()

    fake_get = Mock(return_value=fake_response)
    monkeypatch.setattr('french_verb_trainer.data_loader.requests.get', fake_get)

    return fake_get


def test_successful_download(database_path, mock_requests_get):
    """Download the database when the file does not exist."""
    load_database(database_path)

    assert database_path.exists()
    assert database_path.read_bytes() == b'fake database content'


def test_skip_download_if_file_exists(database_path, mock_requests_get):
    """Skip the download when the file already exists."""
    database_path.write_bytes(b'existing content')

    load_database(database_path)

    mock_requests_get.assert_not_called()
    assert database_path.read_bytes() == b'existing content'


def test_raise_error_on_network_failure(database_path, mock_requests_get):
    """Raise an error on network request failure."""
    mock_requests_get.return_value.raise_for_status.side_effect = requests.exceptions.ConnectionError('Network error')

    with pytest.raises(RuntimeError, match=r'Cannot download database'):
        load_database(database_path)

    assert not database_path.exists()
