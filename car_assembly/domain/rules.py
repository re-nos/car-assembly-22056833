from dataclasses import dataclass
from typing import Optional

from car_assembly.domain.parts import Brake, CarType, Engine, Steering


@dataclass(frozen=True)
class CompatibilityResult:
    ok: bool
    reason: Optional[str] = None


# 규칙은 (조건, 실패 사유) 데이터 테이블로 관리한다.
# 신규 조합을 추가/변경할 때는 이 표만 수정하면 된다 (호출부의 if/elif를 건드리지 않음).
# 여러 규칙에 동시에 해당하는 조합은 목록 순서상 먼저 나온 규칙이 우선한다 (기존 assemble.py의 if/elif 순서를 그대로 특성화).
_RULES = [
    (
        lambda t, e, b, s: t == CarType.SEDAN and b == Brake.CONTINENTAL,
        "Sedan에는 Continental제동장치 사용 불가",
    ),
    (
        lambda t, e, b, s: t == CarType.SUV and e == Engine.TOYOTA,
        "SUV에는 TOYOTA엔진 사용 불가",
    ),
    (
        lambda t, e, b, s: t == CarType.TRUCK and e == Engine.WIA,
        "Truck에는 WIA엔진 사용 불가",
    ),
    (
        lambda t, e, b, s: t == CarType.TRUCK and b == Brake.MANDO,
        "Truck에는 Mando제동장치 사용 불가",
    ),
    (
        lambda t, e, b, s: b == Brake.BOSCH and s != Steering.BOSCH,
        "Bosch제동장치에는 Bosch조향장치 이외 사용 불가",
    ),
]


def check_compatibility(
    car_type: CarType, engine: Engine, brake: Brake, steering: Steering
) -> CompatibilityResult:
    for is_violated, reason in _RULES:
        if is_violated(car_type, engine, brake, steering):
            return CompatibilityResult(ok=False, reason=reason)
    return CompatibilityResult(ok=True)
