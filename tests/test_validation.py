import pytest

from car_assembly.domain.validation import is_valid_selection


@pytest.mark.parametrize(
    "step, ans, expected",
    [
        # step 0 - 차량 타입: 1~3
        (0, 1, True),
        (0, 3, True),
        (0, 0, False),
        (0, 4, False),
        # step 1 - 엔진: 0~4 (0 = 뒤로가기)
        (1, 0, True),
        (1, 4, True),
        (1, -1, False),
        (1, 5, False),
        # step 2 - 제동장치: 0~3
        (2, 0, True),
        (2, 3, True),
        (2, -1, False),
        (2, 4, False),
        # step 3 - 조향장치: 0~2
        (3, 0, True),
        (3, 2, True),
        (3, -1, False),
        (3, 3, False),
        # step 4 - Run/Test 선택: 0~2
        (4, 0, True),
        (4, 2, True),
        (4, -1, False),
        (4, 3, False),
    ],
)
def test_is_valid_selection(step, ans, expected):
    assert is_valid_selection(step, ans) is expected
