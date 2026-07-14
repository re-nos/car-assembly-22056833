from dataclasses import dataclass
from enum import Enum

from car_assembly.domain.parts import Brake, CarType, Engine, Steering
from car_assembly.domain.rules import check_compatibility


@dataclass(frozen=True)
class CarSpec:
    car_type: CarType
    engine: Engine
    brake: Brake
    steering: Steering


class RunStatus(Enum):
    INCOMPATIBLE = "incompatible"
    ENGINE_BROKEN = "engine_broken"
    RUNNING = "running"


@dataclass(frozen=True)
class RunResult:
    status: RunStatus
    message: str


_CAR_TYPE_LABELS = {CarType.SEDAN: "Sedan", CarType.SUV: "SUV", CarType.TRUCK: "Truck"}
_ENGINE_LABELS = {Engine.GM: "GM", Engine.TOYOTA: "TOYOTA", Engine.WIA: "WIA"}
_BRAKE_LABELS = {
    Brake.MANDO: "Mando",
    Brake.CONTINENTAL: "Continental",
    Brake.BOSCH: "Bosch",
}
_STEERING_LABELS = {Steering.BOSCH: "Bosch", Steering.MOBIS: "Mobis"}


def run(spec: CarSpec) -> RunResult:
    compatibility = check_compatibility(spec.car_type, spec.engine, spec.brake, spec.steering)
    if not compatibility.ok:
        return RunResult(status=RunStatus.INCOMPATIBLE, message="자동차가 동작되지 않습니다")

    if spec.engine == Engine.BROKEN:
        return RunResult(
            status=RunStatus.ENGINE_BROKEN,
            message="엔진이 고장나있습니다.\n자동차가 움직이지 않습니다.",
        )

    message = "\n".join(
        [
            f"Car Type : {_CAR_TYPE_LABELS[spec.car_type]}",
            f"Engine   : {_ENGINE_LABELS[spec.engine]}",
            f"Brake    : {_BRAKE_LABELS[spec.brake]}",
            f"Steering : {_STEERING_LABELS[spec.steering]}",
            "자동차가 동작됩니다.",
        ]
    )
    return RunResult(status=RunStatus.RUNNING, message=message)


def evaluate(spec: CarSpec) -> str:
    # 기존 assemble.py의 test_produced_car()와 동일하게, 엔진 고장 여부는
    # 검사하지 않고 호환성 규칙만 평가한다 (TEST_CASES.md 4번 항목 참고).
    compatibility = check_compatibility(spec.car_type, spec.engine, spec.brake, spec.steering)
    if not compatibility.ok:
        return f"FAIL\n{compatibility.reason}"
    return "PASS"
