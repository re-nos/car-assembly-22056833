from car_assembly.domain.car import CarSpec, RunStatus, evaluate, run
from car_assembly.domain.parts import Brake, CarType, Engine, Steering


def make_spec(car_type=CarType.SEDAN, engine=Engine.GM, brake=Brake.MANDO, steering=Steering.BOSCH):
    return CarSpec(car_type=car_type, engine=engine, brake=brake, steering=steering)


def test_run_reports_incompatible_when_rule_violated():
    spec = make_spec(car_type=CarType.SEDAN, brake=Brake.CONTINENTAL)

    result = run(spec)

    assert result.status is RunStatus.INCOMPATIBLE
    assert result.message == "자동차가 동작되지 않습니다"


def test_run_reports_engine_broken_when_compatible_but_engine_broken():
    spec = make_spec(engine=Engine.BROKEN)

    result = run(spec)

    assert result.status is RunStatus.ENGINE_BROKEN
    assert result.message == "엔진이 고장나있습니다.\n자동차가 움직이지 않습니다."


def test_run_builds_car_when_compatible_and_engine_ok():
    spec = make_spec(
        car_type=CarType.SEDAN,
        engine=Engine.GM,
        brake=Brake.MANDO,
        steering=Steering.BOSCH,
    )

    result = run(spec)

    assert result.status is RunStatus.RUNNING
    assert result.message == (
        "Car Type : Sedan\n"
        "Engine   : GM\n"
        "Brake    : Mando\n"
        "Steering : Bosch\n"
        "자동차가 동작됩니다."
    )


def test_evaluate_reports_fail_with_reason_when_incompatible():
    spec = make_spec(car_type=CarType.SUV, engine=Engine.TOYOTA)

    result = evaluate(spec)

    assert result == "FAIL\nSUV에는 TOYOTA엔진 사용 불가"


def test_evaluate_reports_pass_when_compatible():
    spec = make_spec(
        car_type=CarType.SEDAN,
        engine=Engine.GM,
        brake=Brake.MANDO,
        steering=Steering.BOSCH,
    )

    result = evaluate(spec)

    assert result == "PASS"


def test_evaluate_ignores_broken_engine_like_legacy_test_produced_car():
    # 기존 test_produced_car()는 엔진 고장 여부를 검사하지 않는다 (TEST_CASES.md 4번 항목).
    # 리팩토링 시에도 이 동작을 우선 그대로 특성화한다.
    spec = make_spec(engine=Engine.BROKEN)

    result = evaluate(spec)

    assert result == "PASS"
