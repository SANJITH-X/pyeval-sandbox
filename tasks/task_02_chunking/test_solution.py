import pytest
from solution import chunk_list


def test_exact_multiple():
    assert chunk_list([1, 2, 3, 4], 2) == [[1, 2], [3, 4]]


def test_remainder_chunk():
    assert chunk_list([1, 2, 3, 4, 5], 2) == [[1, 2], [3, 4], [5]]


def test_single_element():
    assert chunk_list([42], 3) == [[42]]


def test_empty_list():
    assert chunk_list([], 3) == []


def test_invalid_size():
    with pytest.raises(ValueError):
        chunk_list([1, 2], 0)
