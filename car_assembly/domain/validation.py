# 각 단계(step)별 유효 입력 범위를 데이터 테이블로 관리한다.
# 신규 단계가 추가되어도 이 표만 수정하면 되고, if/elif 체인을 늘릴 필요가 없다.
_STEP_RANGES = {
    0: (1, 3),  # 차량 타입
    1: (0, 4),  # 엔진 (0 = 뒤로가기)
    2: (0, 3),  # 제동장치
    3: (0, 2),  # 조향장치
    4: (0, 2),  # Run/Test 선택
}


def is_valid_selection(step: int, ans: int) -> bool:
    if step not in _STEP_RANGES:
        raise ValueError(f"알 수 없는 step입니다: {step}")

    low, high = _STEP_RANGES[step]
    return low <= ans <= high
