import sys
import time

from car_assembly.domain.car import CarSpec, RunStatus, evaluate, run
from car_assembly.domain.parts import Brake, CarType, Engine, Steering
from car_assembly.domain.validation import is_valid_selection

CLEAR_SCREEN = "\033[H\033[2J"

CAR_TYPE_STEP = 0
ENGINE_STEP = 1
BRAKE_STEP = 2
STEERING_STEP = 3
RUN_TEST_STEP = 4

CAR_TYPE_BY_ANSWER = {1: CarType.SEDAN, 2: CarType.SUV, 3: CarType.TRUCK}
ENGINE_BY_ANSWER = {1: Engine.GM, 2: Engine.TOYOTA, 3: Engine.WIA, 4: Engine.BROKEN}
BRAKE_BY_ANSWER = {1: Brake.MANDO, 2: Brake.CONTINENTAL, 3: Brake.BOSCH}
STEERING_BY_ANSWER = {1: Steering.BOSCH, 2: Steering.MOBIS}

CAR_TYPE_NAMES = {CarType.SEDAN: "Sedan", CarType.SUV: "SUV", CarType.TRUCK: "Truck"}
ENGINE_SELECTED_MESSAGES = {
    Engine.GM: "GM 엔진을 선택하셨습니다.",
    Engine.TOYOTA: "TOYOTA 엔진을 선택하셨습니다.",
    Engine.WIA: "WIA 엔진을 선택하셨습니다.",
    Engine.BROKEN: "고장난 엔진을 선택하셨습니다.",
}
BRAKE_NAMES = {Brake.MANDO: "MANDO", Brake.CONTINENTAL: "CONTINENTAL", Brake.BOSCH: "BOSCH"}
STEERING_NAMES = {Steering.BOSCH: "BOSCH", Steering.MOBIS: "MOBIS"}

RANGE_ERROR_MESSAGES = {
    CAR_TYPE_STEP: "ERROR :: 차량 타입은 1 ~ 3 범위만 선택 가능",
    ENGINE_STEP: "ERROR :: 엔진은 1 ~ 4 범위만 선택 가능",
    BRAKE_STEP: "ERROR :: 제동장치는 1 ~ 3 범위만 선택 가능",
    STEERING_STEP: "ERROR :: 조향장치는 1 ~ 2 범위만 선택 가능",
    RUN_TEST_STEP: "ERROR :: Run 또는 Test 중 하나를 선택 필요",
}


def delay(ms):
    time.sleep(ms / 1000.0)


def clear():
    sys.stdout.write(CLEAR_SCREEN)
    sys.stdout.flush()


def show_menu(step):
    clear()
    if step == CAR_TYPE_STEP:
        print("        ______________")
        print("       /|            |")
        print("  ____/_|_____________|____")
        print(" |                      O  |")
        print(" '-(@)----------------(@)--'")
        print("===============================")
        print("어떤 차량 타입을 선택할까요?")
        print("1. Sedan")
        print("2. SUV")
        print("3. Truck")
    elif step == ENGINE_STEP:
        print("어떤 엔진을 탑재할까요?")
        print("0. 뒤로가기")
        print("1. GM")
        print("2. TOYOTA")
        print("3. WIA")
        print("4. 고장난 엔진")
    elif step == BRAKE_STEP:
        print("어떤 제동장치를 선택할까요?")
        print("0. 뒤로가기")
        print("1. MANDO")
        print("2. CONTINENTAL")
        print("3. BOSCH")
    elif step == STEERING_STEP:
        print("어떤 조향장치를 선택할까요?")
        print("0. 뒤로가기")
        print("1. BOSCH")
        print("2. MOBIS")
    elif step == RUN_TEST_STEP:
        print("멋진 차량이 완성되었습니다.")
        print("0. 처음 화면으로 돌아가기")
        print("1. RUN")
        print("2. Test")
    print("===============================")


class CarAssemblySession:
    """사용자의 단계별 선택을 누적해 최종 CarSpec을 만드는 얇은 상태 보관소.

    검증/조립 로직은 담지 않고 domain 계층 함수(run/evaluate)를 호출만 한다.
    """

    def __init__(self):
        self.car_type = None
        self.engine = None
        self.brake = None
        self.steering = None

    def select_car_type(self, answer):
        self.car_type = CAR_TYPE_BY_ANSWER[answer]
        print(f"차량 타입으로 {CAR_TYPE_NAMES[self.car_type]}을 선택하셨습니다.")

    def select_engine(self, answer):
        self.engine = ENGINE_BY_ANSWER[answer]
        print(ENGINE_SELECTED_MESSAGES[self.engine])

    def select_brake(self, answer):
        self.brake = BRAKE_BY_ANSWER[answer]
        print(f"{BRAKE_NAMES[self.brake]} 제동장치를 선택하셨습니다.")

    def select_steering(self, answer):
        self.steering = STEERING_BY_ANSWER[answer]
        print(f"{STEERING_NAMES[self.steering]} 조향장치를 선택하셨습니다.")

    def to_spec(self) -> CarSpec:
        return CarSpec(
            car_type=self.car_type,
            engine=self.engine,
            brake=self.brake,
            steering=self.steering,
        )


def main():
    session = CarAssemblySession()
    step = CAR_TYPE_STEP

    while True:
        show_menu(step)
        buf = input("INPUT > ").strip()

        if buf == "exit":
            print("바이바이")
            break

        try:
            answer = int(buf)
        except ValueError:
            print("ERROR :: 숫자만 입력 가능")
            delay(800)
            continue

        if not is_valid_selection(step, answer):
            print(RANGE_ERROR_MESSAGES[step])
            delay(800)
            continue

        if answer == 0:
            if step == RUN_TEST_STEP:
                step = CAR_TYPE_STEP
            elif step > CAR_TYPE_STEP:
                step -= 1
            continue

        if step == CAR_TYPE_STEP:
            session.select_car_type(answer)
            delay(800)
            step = ENGINE_STEP
        elif step == ENGINE_STEP:
            session.select_engine(answer)
            delay(800)
            step = BRAKE_STEP
        elif step == BRAKE_STEP:
            session.select_brake(answer)
            delay(800)
            step = STEERING_STEP
        elif step == STEERING_STEP:
            session.select_steering(answer)
            delay(800)
            step = RUN_TEST_STEP
        elif step == RUN_TEST_STEP:
            if answer == 1:
                print(run(session.to_spec()).message)
                delay(2000)
            elif answer == 2:
                print("Test...")
                delay(1500)
                print(evaluate(session.to_spec()))
                delay(2000)
