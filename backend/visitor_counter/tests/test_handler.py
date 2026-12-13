from unittest.mock import Mock

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from handler import increment_counter


def test_increment_counter_returns_updated_count():
    mock_table = Mock()

    mock_table.update_item.return_value = {"Attributes": {"count": 10}}

    result = increment_counter(mock_table)

    assert result == 10

    mock_table.update_item.assert_called_once()


def test_increment_counter_returns_one_for_first_visit():
    mock_table = Mock()

    mock_table.update_item.return_value = {"Attributes": {"count": 1}}

    result = increment_counter(mock_table)

    assert result == 1


def test_increment_counter_uses_atomic_increment():
    mock_table = Mock()

    mock_table.update_item.return_value = {"Attributes": {"count": 5}}

    increment_counter(mock_table)

    kwargs = mock_table.update_item.call_args.kwargs

    assert kwargs["Key"] == {"id": "visitors"}
    assert kwargs["ExpressionAttributeValues"] == {":increment": 1}
    assert kwargs["ReturnValues"] == "UPDATED_NEW"
