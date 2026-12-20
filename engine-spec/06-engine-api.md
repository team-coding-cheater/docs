# 06. 엔진 호출 API

메인 서버(Spring Boot)가 AI 서버 엔진을 부르는 형식이다. 작업은 4개다. 경로와 세부 형식은 임시안이라 기술 명세서의 API 규칙에 맞춰 바꿔야 한다. (🔶 D-37)

| 작업 | 경로 | 언제 |
| --- | --- | --- |
| `createGame` | `POST /engine/v1/games` | 플레이 시작 (CHAR-06) |
| `submitTurn` | `POST /engine/v1/turns` | 유저가 행동 제출 (PLAY-06) |
| `createEnding` | `POST /engine/v1/endings` | `ended: true`를 받은 뒤 |
| `validateStage` | `POST /engine/v1/stages/validate` | 스테이지 폴더를 Git에 올릴 때 |

외부에 공개하지 않는 내부 API다. 인증은 기술 명세서에서 정한다. 요청·응답은 JSON이고, 아래 `state`는 문서 04의 GameState 전체다.

## 1. createGame

```json
{
  "requestId": "6f1c...",
  "gameId": "g-0001",
  "stageId": "sg-caocao-190",
  "stageVersion": "0.2.0",
  "difficulty": "normal"
}
```

`stageVersion`을 생략하면 approved 상태의 가장 높은 버전을 쓴다.

```json
{
  "requestId": "6f1c...",
  "state": { "gameId": "g-0001", "turn": 0 },
  "briefing": {
    "title": "삼국지 · 조조",
    "world": "후한 말, 황건의 난 이후 ...",
    "character": [{ "label": "시작 신분", "value": "반동탁 연합의 장수..." }],
    "npcs": [{ "id": "npc-yuanshao", "name": "원소", "goal": "하북을 차지하고...", "relation": 40 }],
    "indicators": [{ "path": "resources.troops", "label": "병력", "value": 5000 }]
  },
  "openingFallback": false
}
```

첫 상황과 행동 예시는 `state.currentSituation`과 `state.currentHints`에 들어 있다. `briefing`은 스테이지 패키지에서 그대로 꺼낸 값이며 BRIEF-01~04 화면에 쓴다. `openingFallback`이 true면 기본 오프닝을 썼다는 뜻이다.

## 2. submitTurn

```json
{
  "requestId": "a82e...",
  "userInput": "원소를 찾아가 함께 출병하자고 설득한다",
  "state": { "gameId": "g-0001", "turn": 0 }
}
```

응답의 `result`는 세 가지다.

| result | 뜻 | `turn` | `rejection` | `state` |
| --- | --- | --- | --- | --- |
| `applied` | 정상 처리 | 있음 | null | 새 상태 |
| `rejected` | 입력 거절 | null | 있음 | impossible은 그대로, violation은 `turn`만 1 증가 |
| `fallback` | 재생성 2회 실패 | null | null | 그대로 |

```json
{
  "requestId": "a82e...",
  "result": "applied",
  "turn": {
    "number": 1,
    "outcome": "partial",
    "narrative": "원소는 당신의 말을 끝까지 들었다. ...",
    "elapsedMonths": 2,
    "events": [{ "title": "공동 출병 약속", "npcId": "npc-yuanshao" }],
    "appliedChanges": [
      { "path": "resources.troops", "label": "병력", "before": 5000, "after": 5800, "reason": "지역 호족이 병사를 대주었다" }
    ]
  },
  "rejection": null,
  "message": null,
  "ended": false,
  "endReason": null,
  "state": { "gameId": "g-0001", "turn": 1 }
}
```

입력이 거절되면 아래처럼 온다.

```json
{
  "requestId": "a82e...",
  "result": "rejected",
  "turn": null,
  "rejection": {
    "verdict": "impossible",
    "reason": "그런 무기는 이 시대 누구도 본 적이 없습니다.",
    "turnConsumed": false
  },
  "message": null,
  "ended": false,
  "endReason": null,
  "state": { "gameId": "g-0001", "turn": 0 }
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
    "typeId": "end-founder",
    "typeName": "새 시대의 기틀",
    "cleared": true,
    "title": "새 시대를 연 승상",
    "finalInfo": { "age": 65, "location": "낙양", "cause": "병사" },
    "summary": "...",
    "timeline": [{ "date": { "year": 190, "month": 2 }, "title": "장안 천도", "major": true }],
    "comparison": "...",
    "honorific": "난세의 설계자",
    "score": { "quantitative": 36.2, "qualitative": 37.5, "total": 74, "grade": "B" },
    "comment": "외교로 시간을 번 선택이 일관되게 이어졌다."
  },
  "endingFallback": false
}
```

`state.status`가 ended가 아니면 `GAME_NOT_ENDED`로 거절한다. `finalInfo.cause`는 `state.deathCause`이며, 죽음이 아닌 종료에서는 null이다.

## 4. validateStage

스테이지 폴더의 모든 파일을 파일 이름과 내용으로 보낸다.

```json
{
  "files": {
    "stage.md": "---\nstageId: sg-caocao-190\n...",
    "world.md": "## 세계관 요약\n...",
    "endings.md": "## 종료 조건\n..."
  }
}
```

```json
{
  "valid": false,
  "errors": [{ "file": "endings.md", "section": "종료 조건", "message": "warnIdleTurns가 endIdleTurns보다 작아야 합니다" }]
}
```

## 5. 오류 코드

오류 응답은 `{ "requestId": "...", "error": { "code": "...", "message": "..." } }` 형식이다. 오류가 나면 상태는 바뀌지 않는다.

### 엔진이 돌려주는 오류

| 코드 | HTTP | 뜻 | 메인 서버의 대응 |
| --- | --- | --- | --- |
| `STAGE_NOT_FOUND` | 404 | 스테이지 또는 버전이 없음 | 생성 실패, 코인 차감 안 함 |
| `STAGE_INVALID` | 422 | 형식 오류 또는 미검수 | 생성 실패, 관리자 알림 |
| `INPUT_REJECTED` | 400 | 빈 입력 또는 300자 초과 | 오류 표시 |
| `GAME_ENDED` | 409 | 끝난 게임의 상태로 턴을 제출 | 엔딩 화면으로 이동 |
| `GAME_NOT_ENDED` | 409 | 끝나지 않은 게임의 엔딩을 요청 | 오류 기록 |
| `MODEL_TIMEOUT` | 504 | 재시도까지 시간 초과 | 입력을 남기고 재시도 안내 |
| `MODEL_ERROR` | 502 | 모델 제공자 오류 | 입력을 남기고 재시도 안내 |

### 메인 서버가 직접 처리하는 것

엔진은 게임을 저장하지 않으므로 아래는 엔진이 알 수 없다. 메인 서버가 엔진을 부르기 전에 확인한다. (🔶 D-40)

| 코드 | 확인 방법 |
| --- | --- |
| `TURN_MISMATCH` | 웹이 보낸 턴 번호와 DB의 `state.turn`을 비교 |
| `TURN_IN_PROGRESS` | 같은 게임의 턴이 처리 중이면 거절 |
| 중복 요청 | 처리한 `requestId`면 저장해 둔 응답을 반환 |
| 하루 턴 한도, 분당 입력 한도 | 사용자별로 횟수 확인 |
