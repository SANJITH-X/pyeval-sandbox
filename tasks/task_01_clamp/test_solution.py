from solution import clamp


def test_inside_range():
    assert clamp(5, 1, 10) == 5


def test_below_low():
    assert clamp(-3, 0, 10) == 0


def test_above_high():
    assert clamp(25, 0, 10) == 10


def test_equal_bounds():
    assert clamp(0, 0, 10) == 0
    assert clamp(10, 0, 10) == 10