import pytest

from car_assembly.domain.parts import Brake, CarType, Engine, Steering
from car_assembly.domain.rules import check_compatibility


@pytest.mark.parametrize(
    "car_type, engine, brake, steering, expected_reason",
    [
        # 1) Sedan + Continental -> FAIL
        (
            CarType.SEDAN,
            Engine.GM,
            Brake.CONTINENTAL,
            Steering.BOSCH,
            "Sedan에는 Continental제동장치 사용 불가",
        ),
        # 2) SUV + TOYOTA -> FAIL
        (
            CarType.SUV,
            Engine.TOYOTA,
            Brake.MANDO,
            Steering.BOSCH,
            "SUV에는 TOYOTA엔진 사용 불가",
        ),
        # 3) Truck + WIA -> FAIL
        (
            CarType.TRUCK,
            Engine.WIA,
            Brake.CONTINENTAL,
            Steering.BOSCH,
            "Truck에는 WIA엔진 사용 불가",
        ),
        # 4) Truck + Mando -> FAIL
        (
            CarType.TRUCK,
            Engine.GM,
            Brake.MANDO,
            Steering.BOSCH,
            "Truck에는 Mando제동장치 사용 불가",
        ),
        # 5) Bosch 브레이크 + non-Bosch 조향 -> FAIL
        (
            CarType.SEDAN,
            Engine.GM,
            Brake.BOSCH,
            Steering.MOBIS,
            "Bosch제동장치에는 Bosch조향장치 이외 사용 불가",
        ),
    ],
)
def test_check_compatibility_fails_with_reason(
    car_type, engine, brake, steering, expected_reason
):
    result = check_compatibility(car_type, engine, brake, steering)

    assert result.ok is False
    assert result.reason == expected_reason


@pytest.mark.parametrize(
    "car_type, engine, brake, steering",
    [
        # 6) 정상 조합
        (CarType.SEDAN, Engine.GM, Brake.MANDO, Steering.BOSCH),
        # 7) 정상 조합 (Sedan이 아니므로 Continental 규칙 미해당)
        (CarType.SUV, Engine.GM, Brake.CONTINENTAL, Steering.MOBIS),
    ],
)
def test_check_compatibility_passes(car_type, engine, brake, steering):
    result = check_compatibility(car_type, engine, brake, steering)

    assert result.ok is True
    assert result.reason is None


def test_first_matching_rule_wins_when_multiple_rules_apply():
    # Sedan + Continental 이면서 동시에 Bosch 조향 규칙과는 무관한 조합
    # 원본 코드의 if/elif 순서상 Sedan+Continental 규칙이 먼저 평가된다.
    result = check_compatibility(
        CarType.SEDAN, Engine.TOYOTA, Brake.CONTINENTAL, Steering.BOSCH
    )

    assert result.ok is False
    assert result.reason == "Sedan에는 Continental제동장치 사용 불가"
