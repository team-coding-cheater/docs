---
rulebookVersion: 1.0.0
defaults:                  # 스테이지 패키지의 "종료 조건"이 같은 이름으로 덮어쓸 수 있다
  narrativeMin: 300
  narrativeMax: 600
  hintCount: 3
  endIdleTurns: 10
  warnIdleTurns: 7
  targetTurns: 20
  maxTurns: 30
  omenHealth: 30           # 🔶 D-35
  maxElapsedMonths: 60     # 🔶 D-26
---

# 공통 룰북

모든 스테이지에 공통으로 적용하는 규칙이다. 이 파일에는 버전과 기본 수치만 두고 규칙은 분류별 파일에 적는다. 형식은 [문서 02](../engine-spec/02-rulebook-stage-package.md)를 본다.

| 파일 | ID | 내용 |
| --- | --- | --- |
| [safety-rules.md](safety-rules.md) | S | 받지 않을 입력과 쓰지 않을 내용 |
| [plausibility-rules.md](plausibility-rules.md) | H | 시대와 상황에 맞는 전개인지 가르는 기준 |
| [input-rules.md](input-rules.md) | V | 유저 입력을 ok, impossible, violation으로 나누는 기준 |
| [progress-rules.md](progress-rules.md) | P | 한 턴을 쓰는 방법과 엔딩 분류, 역사 비교의 기준 |
| [ending-rules.md](ending-rules.md) | E | 이야기가 끝나는 조건과 죽음을 다루는 방법 |

규칙 본문의 `{{이름}}`은 엔진이 위 `defaults` 또는 스테이지의 "종료 조건" 값으로 바꿔 넣는다.
