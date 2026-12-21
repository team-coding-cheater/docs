# 06. 엔진 호출 API

메인 서버(Spring Boot)가 AI 서버 엔진을 부르는 형식이다. 작업은 4개다. 경로와 세부 형식은 임시안이라 기술 명세서의 API 규칙에 맞춰 바꿔야 한다. (🔶 D-37)

| 작업 | 경로 | 언제 |
| --- | --- | --- |
| `createGame` | `POST /engine/v1/games` | 플레이 시작 (MAKE-05) |
| `submitTurn` | `POST /engine/v1/turns` | 유저가 행동 제출 (PLAY-06), 분기점 되돌리기 (REC-06) |
| `createEnding` | `POST /engine/v1/endings` | `ended: true`를 받은 뒤 |
| `validateStage` | `POST /engine/v1/stages/validate` | 스테이지 폴더를 Git에 올릴 때 |

외부에 공개하지 않는 내부 API다. 인증은 기술 명세서에서 정한다. 요청·응답은 JSON이고, 아래 `state`는 문서 04의 GameState 전체다.

## 1. createGame

```json
{
  "requestId": "6f1c...",
  "gameId": "g-0001",
  "stageId": "sg-184",
  "stageVersion": "0.1.0",
  "character": { "gender": "male", "originId": "yingchuan-gentry", "birthYear": 166 }
}
```

- `stageVersion`을 생략하면 approved 상태의 가장 높은 버전을 쓴다.
- `character`를 통째로 생략하거나 일부 항목만 보내면, 빠진 항목은 스테이지의 추천 출생 배경으로 채운다.
- 출신 후보에 없는 `originId`나 범위 밖의 `birthYear`는 `CHARACTER_INVALID`로 거절한다.

```json
{
  "requestId": "6f1c...",
  "state": { "gameId": "g-0001", "turn": 0 },
  "opening": {
    "title": "삼국지",
    "growth": "166년, 당신은 영천의 호족 곽씨 집안에서 둘째로 태어났다. ...",
    "world": "후한 말, 조정은 환관과 외척의 다툼으로 ...",
    "player": {
      "name": "곽윤", "gender": "male", "origin": "예주 영천군의 지방 호족 집안",
      "birthYear": 166, "age": 18, "location": "영천"
    },
    "npcs": [{ "id": "npc-caocao", "name": "조조", "goal": "...", "relation": 0 }],
    "indicators": [{ "path": "resources.troops", "label": "병력", "value": 300 }]
  },
  "openingFallback": false
}
```

첫 상황과 행동 예시는 `state.currentSituation`과 `state.currentHints`에 들어 있다. `opening.growth`는 진행 모델이 쓴 성장 요약이고(OPEN-01), 나머지는 스테이지 패키지와 초기 상태에서 그대로 꺼낸 값이다(OPEN-02~05). `openingFallback`이 true면 기본 오프닝을 썼다는 뜻이다.

## 2. submitTurn

```json
{
  "requestId": "a82e...",
  "userInput": "의병을 이끌고 관군 진영을 찾아가 함께 싸우겠다고 청한다",
  "state": { "gameId": "g-0001", "turn": 1 }
}
```

분기점 되돌리기(REC-06)도 같은 작업이다. 메인 서버가 보관해 둔 이전 턴의 상태를 `state`에 넣어 보내면 된다.

응답의 `result`는 세 가지다.

| result | 뜻 | `turn` | `rejection` | `state` |
| --- | --- | --- | --- | --- |
| `applied` | 정상 처리 | 있음 | null | 새 상태 |
| `rejected` | 입력 경고 (notFirstPerson, impossible, violation) | null | 있음 | 그대로 |
| `fallback` | 재생성 2회 실패 | null | null | 그대로 |

```json
{
  "requestId": "a82e...",
  "result": "applied",
  "turn": {
    "number": 2,
    "outcome": "partial",
    "narrative": "당신은 의병을 이끌고 관군 진영을 찾았다. ...",
    "elapsedMonths": 1,
    "events": [{ "title": "관군 진영 방문", "npcId": "npc-caocao" }],
    "appliedChanges": [
      { "path": "resources.troops", "label": "병력", "before": 300, "after": 450, "reason": "이웃 마을 장정들이 의병에 합류했다" }
    ]
  },
  "rejection": null,
  "message": null,
  "ended": false,
  "endReason": null,
  "state": { "gameId": "g-0001", "turn": 2 }
}
```

입력이 경고를 받으면 아래처럼 온다 (PLAY-07).

```json
{
  "requestId": "a82e...",
  "result": "rejected",
  "turn": null,
  "rejection": {
    "verdict": "notFirstPerson",
    "reason": "조조가 어찌할지는 조조가 정할 일입니다. 당신이 할 일을 말해 주십시오."
  },
  "message": null,
  "ended": false,
  "endReason": null,
  "state": { "gameId": "g-0001", "turn": 1 }
}
```

`fallback`일 때는 `message`에 화면에 보여줄 기본 문구가 들어간다.

## 3. createEnding

엔딩은 마지막 턴과 따로 만든다. (🔶 D-23)

```json
{
  "requestId": "c07b...",
  "state": { "gameId": "g-0001", "status": "ended", "endReason": "death", "deathCause": "병사" }
}
```

```json
{
  "requestId": "c07b...",
  "ending": {
    "endReason": "death",
    "title": "영천에서 일어난 의병장",
    "finalInfo": { "name": "곽윤", "age": 52, "location": "허현", "cause": "병사" },
    "summary": "...",
    "eraSummary": "...",
    "timeline": [{ "date": { "year": 184, "month": 2 }, "title": "황건적의 난", "major": true }]
  },
  "endingFallback": false
}
```

`state.status`가 ended가 아니면 `GAME_NOT_ENDED`로 거절한다. `finalInfo.cause`는 `state.deathCause`이며, 죽음이 아닌 종료에서는 null이다. 결과 이미지 저장과 공유(END-08, 09)는 이 값으로 메인 서버와 웹이 만든다.

## 4. validateStage

스테이지 폴더의 모든 파일을 파일 이름과 내용으로 보낸다.

```json
{
  "files": {
    "stage.md": "---\nstageId: sg-184\n...",
    "world.md": "## 세계관 요약\n...",
    "birth.md": "## 출생 배경\n..."
  }
}
```

```json
{
  "valid": false,
  "errors": [{ "file": "birth.md", "section": "출생 배경", "message": "recommended.birthYear가 birthYears 범위 밖입니다" }]
}
```

## 5. 오류 코드

오류 응답은 `{ "requestId": "...", "error": { "code": "...", "message": "..." } }` 형식이다. 오류가 나면 상태는 바뀌지 않는다.

### 엔진이 돌려주는 오류

| 코드 | HTTP | 뜻 | 메인 서버의 대응 |
| --- | --- | --- | --- |
| `STAGE_NOT_FOUND` | 404 | 스테이지 또는 버전이 없음 | 생성 실패, 코인 차감 안 함 |
| `STAGE_INVALID` | 422 | 형식 오류 또는 미검수 | 생성 실패, 관리자 알림 |
| `CHARACTER_INVALID` | 422 | 출신 후보에 없거나 출생 연도가 범위 밖 | 생성 실패, 인물 만들기 화면으로 |
| `INPUT_REJECTED` | 400 | 빈 입력 또는 300자 초과 | 오류 표시 |
| `GAME_ENDED` | 409 | 끝난 게임의 상태로 턴을 제출 | 엔딩 화면으로 이동 |
| `GAME_NOT_ENDED` | 409 | 끝나지 않은 게임의 엔딩을 요청 | 오류 기록 |
| `MODEL_TIMEOUT` | 504 | 재시도까지 시간 초과 | 입력을 남기고 재시도 안내 |
| `MODEL_ERROR` | 502 | 모델 제공자 오류 | 입력을 남기고 재시도 안내 |

### 메인 서버가 직접 처리하는 것

엔진은 게임을 저장하지 않으므로 아래는 엔진이 알 수 없다. 메인 서버가 엔진을 부르기 전에 확인한다. (🔶 D-40)

| 코드 | 확인 방법 |
| --- | --- |
| `TURN_MISMATCH` | 웹이 보낸 턴 번호와 DB의 `state.turn`을 비교. 되돌리기는 유저가 고른 분기점의 턴 번호와 비교 |
| `TURN_IN_PROGRESS` | 같은 게임의 턴이 처리 중이면 거절 |
| 중복 요청 | 처리한 `requestId`면 저장해 둔 응답을 반환 |
| 하루 턴 한도, 분당 입력 한도 | 사용자별로 횟수 확인 |
