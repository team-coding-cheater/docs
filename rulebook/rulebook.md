---
rulebookVersion: 2.0.0
defaults:                  # 스테이지 패키지의 "종료 조건"이 같은 이름으로 덮어쓸 수 있다
  narrativeMin: 300
  narrativeMax: 600
  hintCount: 3
  endIdleTurns: 10
  warnIdleTurns: 7
  targetTurns: 20
  maxTurns: 30             # 🔶 D-47
  omenHealth: 30           # 🔶 D-35
  omenAge: 55              # 🔶 D-35
  maxElapsedMonths: 60     # 🔶 D-26
---

# 공통 룰북

모든 스테이지에 공통으로 적용하는 규칙이다. 이 파일에는 버전과 기본 수치만 두고 규칙은 분류별 파일에 적는다. 형식은 [문서 02](../engine-spec/02-rulebook-stage-package.md)를 본다.

유저는 그 시대에 새로 태어난 가상 인물(유저 인물)이 되어 1인칭으로만 행동한다. 규칙의 "유저 인물"은 이 인물을 말한다.

| 파일 | ID | 내용 |
| --- | --- | --- |
| [safety-rules.md](safety-rules.md) | S | 받지 않을 입력과 쓰지 않을 내용 |
| [plausibility-rules.md](plausibility-rules.md) | H | 시대와 상황, 유저 인물의 처지에 맞는 전개인지 가르는 기준 |
| [input-rules.md](input-rules.md) | V | 유저 입력을 ok, notFirstPerson, impossible, violation으로 나누는 기준 (1인칭 판정 포함) |
| [progress-rules.md](progress-rules.md) | P | 한 턴을 쓰는 방법 |
| [ending-rules.md](ending-rules.md) | E | 이야기가 끝나는 조건과 죽음을 다루는 방법 |

규칙 본문의 `{{이름}}`은 엔진이 위 `defaults` 또는 스테이지의 "종료 조건" 값으로 바꿔 넣는다.

## 2.0.0에서 바뀐 점

- 1인칭 판정 규칙 V-04~07을 추가하고, 입력 판정에 notFirstPerson을 더했다.
- 유저 인물이 가상 인물이라는 규칙 H-08을 추가했다.
- S-02(결과를 강제하는 입력)를 V-05로 옮겼다. S-02 번호는 비워 둔다.
- 엔딩 유형 분류(P-08)와 실제 역사 비교(P-09)를 지웠다. 번호는 비워 둔다.
- 태그 "평가"를 "엔딩"으로 바꿨다. 엔딩 호출은 `endingWrite`, `endingCheck`다.
- 사망 징후의 나이 기준으로 `omenAge`를 추가했다.
- H-01에서 "쓰는 것"과 "만들려는 시도"를 나눴다. 연도가 되기 전의 기술도 직접 만들려는 시도는 할 수 있다. (영국 산업혁명 스테이지로 검증하며 보완)
- E-05의 영향력 있는 행동에 산업과 기술을 넣고, V-06의 무리 주어를 "이끌거나 속한 무리"로 넓혔다.
