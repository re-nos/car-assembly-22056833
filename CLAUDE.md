# CLAUDE.md

## Commit Convention

커밋 메시지는 아래 형식을 따릅니다.

```
<type>: <subject>

<body (optional)>
```

### type

| type       | 설명                                  |
|------------|---------------------------------------|
| `feat`     | 새로운 기능 추가                      |
| `fix`      | 버그 수정                             |
| `refactor` | 기능 변경 없는 코드 구조 개선         |
| `docs`     | 문서 수정 (README, CLAUDE.md 등)      |
| `style`    | 코드 포맷팅, 세미콜론 등 스타일 변경  |
| `test`     | 테스트 코드 추가/수정                 |
| `chore`    | 빌드, 설정 등 기타 변경               |

### 규칙

- `subject`는 한글 또는 영어로 간결하게 작성하며, 마침표를 붙이지 않습니다.
- 제목은 명령형으로 작성합니다. (예: "수정함" X → "수정" O)
- 하나의 커밋에는 하나의 논리적 변경사항만 포함합니다.
- 본문(body)이 필요한 경우, 제목과 한 줄 띄우고 "무엇을"이 아니라 "왜" 변경했는지 설명합니다.

### 예시

```
feat: 조향장치 유효성 검증 로직 추가

fix: Truck + Mando 조합 오류 검증 누락 수정

refactor: is_valid_check와 test_produced_car 중복 로직 통합
```
