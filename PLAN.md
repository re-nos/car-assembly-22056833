# assemble.py 리팩토링 계획

## 배경 (Why)

현재 `assemble.py`는 다음 문제를 가지고 있음:

- **절차지향적 구조**: 전역 변수 `q0~q4`를 여러 함수가 직접 변경/참조 → 상태 흐름 추적이 어렵고 함수 간 결합도가 높음
- **안전하지 않은 문법**: `except:` bare exception (모든 예외를 무차별로 삼킴, `KeyboardInterrupt`도 포함), 매직 넘버(`1`, `2`, `3` 등)로 분기 처리
- **확장성 부족**: 차종/엔진/브레이크/조향장치 조합이 늘어나면 `show_menu`, `is_valid_range`, `select_*`, `is_valid_check`, `run_produced_car`, `test_produced_car` 등 최소 6곳의 if/elif를 모두 수정해야 함 (OCP 위반)
- **테스트 부재**: 호환성 검증 로직(`is_valid_check`)처럼 핵심 비즈니스 로직이 `input()`, `print()`와 뒤섞여 있어 유닛테스트로 분리하기 어려움

## 목표 아키텍처

```
car_assembly/
├── domain/
│   ├── parts.py       # CarType, Engine, Brake, Steering Enum 정의
│   ├── rules.py        # 부품 호환성 규칙 (데이터 기반, 조합 추가 시 표만 수정)
│   └── car.py          # CarSpec(dataclass), CarBuilder — 조립 상태를 캡슐화
├── cli.py               # 메뉴 출력/입력 처리 (도메인 로직 호출만 담당)
├── main.py              # 진입점
tests/
├── test_rules.py        # 호환성 규칙 유닛테스트
├── test_car_builder.py  # CarBuilder 상태 전이 유닛테스트
```

- **핵심 원칙**: 입출력(CLI)과 순수 로직(domain)을 분리해서, 로직은 `input()`/`print()` 없이 단위 테스트 가능하게 만든다.
- **확장성**: 새 엔진/브레이크/조향장치 추가 시 Enum에 값 추가 + `rules.py`의 규칙 테이블에 항목 추가만으로 끝나도록 만든다 (if/elif 체인 다중 수정 제거).

## 진행 방식 — TDD (테스트 먼저, 리팩토링 나중)

이번 리팩토링은 다음 순서를 원칙으로 진행한다.

1. **기존 코드 기능 파악** → 어떤 입력이 어떤 출력/동작으로 이어지는지 케이스를 표로 정리
2. **그 기능을 검증하는 유닛테스트를 먼저 작성** (아직 리팩토링 전 `assemble.py` 대상, 혹은 이제 막 분리해낼 모듈의 목표 동작 대상) → 테스트를 실행해 의도대로 실패/통과하는지 확인 (Red)
3. **테스트를 통과시키는 최소한의 구현/리팩토링 수행** (Green)
4. **테스트가 계속 통과하는 상태를 유지하면서 구조 개선** (Refactor)
5. 다음 기능 단위로 이동해 1~4 반복

즉, 새 모듈을 만들 때도 "구현 → 테스트"가 아니라 "테스트 → 구현" 순서를 지킨다.

## 단계별 진행 계획

### 1단계 — 현재 기능 파악 및 테스트 케이스 도출
`assemble.py`를 읽고 기능 단위로 분해해 테스트해야 할 케이스를 목록화한다.
- 차종/엔진/브레이크/조향장치 선택 범위 검증 (`is_valid_range`)
- 부품 호환성 규칙 (`is_valid_check` / `test_produced_car`): Sedan+Continental, SUV+Toyota, Truck+WIA, Truck+Mando, Bosch 브레이크+non-Bosch 조향 → 5가지 실패 케이스 + 정상 조합 PASS 케이스
- 고장난 엔진(`4`) 선택 시 `run_produced_car` 동작
- 정상 조립 시 출력 내용 (Car Type/Engine/Brake/Steering 라인)

이 목록이 이후 모든 테스트의 기준이 된다.

### 2단계 — 기존 동작에 대한 유닛테스트 작성 (Red)
1단계에서 도출한 케이스를 pytest로 작성한다. 단, 현재 `assemble.py`는 전역 상태 + `input()`/`print()`가 뒤섞여 있어 그대로는 테스트하기 어려우므로, 테스트는 **리팩토링 이후 기대하는 도메인 함수/클래스의 인터페이스**를 대상으로 먼저 작성한다 (예: `is_compatible(car_type, engine, brake, steering) -> Result`). 이 시점에서는 해당 함수/클래스가 아직 없으므로 테스트는 전부 실패(Red) 상태다.

### 3단계 — 매직 넘버 제거 (Enum) 구현 (Green)
`domain/parts.py`에 `CarType/Engine/Brake/Steering` Enum을 구현해 2단계 테스트 중 타입 관련 테스트를 통과시킨다.

### 4단계 — 호환성 규칙 구현 (Green)
`domain/rules.py`에 호환성 검증 함수를 구현해 2단계에서 작성한 5가지 실패 케이스 + PASS 케이스 테스트를 통과시킨다. 규칙은 if/elif 나열이 아니라 `(조건, 실패 사유)` 데이터 테이블로 구성해 신규 조합 추가 시 표만 수정하면 되게 한다.

### 5단계 — 전역 상태 제거, CarBuilder 구현 (Green)
`CarSpec` dataclass와 `CarBuilder`에 대한 테스트를 먼저 추가(선택 상태 누적, 최종 조립 결과 확인) 후 구현한다. `q0~q4` 전역 변수를 제거한다.

### 6단계 — 안전하지 않은 문법 정리
- `except:` → `except ValueError:` 등 구체적 예외로 한정 (경계 케이스 테스트 추가: 숫자가 아닌 입력, 범위 밖 입력)
- 입력 검증(`is_valid_range`)을 Enum 기반 범위 체크로 재작성하고 해당 테스트로 검증

### 7단계 — Refactor: CLI와 도메인 로직 분리
테스트가 모두 초록불인 상태를 유지하면서, `show_menu`/`input()`/`delay`/`clear` 등 화면 제어를 `cli.py`로 옮기고 도메인 로직은 `domain/`에만 남긴다. 이 단계는 순수 리팩토링이므로 기존 테스트가 깨지지 않는지가 유일한 성공 기준이다.

### 8단계 — 확장성 개선 검토 (신규 부품/기능 추가 없이 리뷰로 확인)
이번 작업은 리팩토링 범위로 한정하며, 실제 신규 엔진/부품이나 기능은 추가하지 않는다. 대신 리팩토링 전/후 구조를 비교해 확장성이 실제로 개선됐는지 문서로 정리한다.
- 리팩토링 전: 부품 조합이 하나 늘어나면 `show_menu`, `is_valid_range`, `select_*`, `is_valid_check`, `run_produced_car`, `test_produced_car` 등 최소 6곳 수정 필요했음
- 리팩토링 후: `domain/parts.py`의 Enum 한 곳 + `domain/rules.py`의 규칙 테이블 한 곳만 수정하면 되는 구조로 바뀌었는지 코드 리뷰로 확인 (실제 수정은 하지 않고, 어떤 파일이 영향받는지만 점검)
- 위 비교 결과를 PLAN.md 또는 별도 노트에 기록하여 확장성 개선을 근거로 남긴다

### 9단계 — 정리 및 커밋
`CLAUDE.md` 커밋 컨벤션에 따라 Red/Green/Refactor 단위로 잘게 나눠 커밋 (`test: ...`, `refactor: ...`). 기존 `assemble.py`는 `main.py` 진입점으로 대체하거나 하위 호환을 위해 얇은 래퍼로 유지할지 결정 필요.

## 검증 방법
- 매 단계마다 `pytest tests/` 실행 → 이전 단계 테스트가 계속 통과하는지 확인 (회귀 방지)
- 새 기능/모듈 추가 시 테스트를 먼저 커밋하고 실패를 확인한 로그를 남긴 뒤 구현 커밋을 이어서 남긴다
- 리팩토링 전/후 동일 입력 시퀀스로 CLI를 수동 실행하여 출력 동일성 최종 확인
