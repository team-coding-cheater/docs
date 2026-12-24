# 04. 상태 데이터와 모델 입출력

엔진이 주고받는 데이터 형식이다. 필드 이름은 camelCase(🔶 D-27)이고, 화면에 나가는 문장은 한국어 문자열이다. 예시 값은 형식 설명용이다.

## 1. 게임 상태 (GameState)

메인 서버가 저장하고 턴마다 엔진에 통째로 보낸다. 메인 서버는 내용을 건드리지 않고 엔진이 돌려준 그대로 저장한다. 분기점 되돌리기(REC-06)를 위해 메인 서버는 턴마다 이 상태를 남겨 둔다.

```json
{
  "gameId": "g-0001",
  "stageId": "sg-184",
  "stageVersion": "0.1.0",
  "rulebookVersion": "2.0.0",
  "status": "playing",
  "endReason": null,
  "deathCause": null,
  "player": { "name": "곽윤", "gender": "male", "originId": "yingchuan-gentry", "birthYear": 166 },
  "turn": 2,
  "date": { "year": 184, "month": 5 },
  "location": "영천",
  "age": 18,
  "health": 92,
  "influence": 14,
  "resources": { "troops": 450, "funds": 36, "publicSupport": 35 },
  "abilities": { "command": 45, "politics": 40, "scheming": 50 },
  "relations": { "npc-caocao": 5, "npc-xunyu": 20 },
  "flags": ["집안에 사병 수백 명이 있다", "고을 사람들을 모아 의병을 꾸렸다"],
  "deadNpcIds": [],
  "timeline": { "tl-yellow-turban": "occurred", "tl-dongzhuo": "pending" },
  "idleTurns": 0,
  "lastRisky": false,
  "omenGiven": false,
  "summary": ["황건적이 고을에 이르자 집안 사병과 마을 장정으로 의병을 꾸렸다."],
  "recentTurns": [
    { "turn": 1, "userInput": "아버지께 사병을 내어 고을을 지키자고 말씀드린다", "outcome": "success", "narrative": "..." }
  ],
  "eventLog": [
    { "turn": 1, "date": { "year": 184, "month": 2 }, "title": "황건적의 난", "major": true }
  ],
  "currentSituation": "관군을 이끄는 장수가 영천으로 내려온다는 소식이 들린다. ...",
  "currentHints": ["...", "...", "..."]
}
```

`relations`와 `timeline`은 예시라서 일부만 적었다. 실제로는 스테이지의 모든 등장인물과 연표 사건이 들어간다.

| 필드 | 타입·범위 | 설명 |
| --- | --- | --- |
| `gameId`, `stageId` | 문자열 | 생성 때 정하고 바꾸지 않음 |
| `stageVersion`, `rulebookVersion` | 문자열 | 진행 중 버전 고정 |
| `status` | playing, ended | CREATING, PAUSED 같은 세션 상태(문서 01)는 메인 서버가 따로 관리 |
| `endReason` | null, death, influenceLost, turnLimit | 종료 사유 |
| `deathCause` | null, 문자열 | 플레이어 인물의 사인. `death.cause`를 저장 |
| `player` | 객체 | 플레이어 인물. 이름, 성별(male, female), 출신 id, 출생 연도. 생성 때 정하고 바꾸지 않음 |
| `turn` | 정수 0~ | 지금까지 소모한 턴 수 |
| `date` | `year`, `month` | 년·월 단위 (🔶 D-26) |
| `location` | 문자열 | 현재 장소. 처음에는 출신의 `location` |
| `age` | 정수 | `date.year - player.birthYear` |
| `health`, `influence` | 0~100 | 건강이 0이면 죽음 |
| `resources`, `abilities` | 숫자 | 항목은 스테이지의 "기본 지표"를 따름 |
| `relations` | NPC id → -100~100 | |
| `flags` | 문장 목록 | 확정된 사실. 추가만 가능. 처음에는 출신의 `flags` |
| `deadNpcIds` | NPC id 목록 | 사망한 등장인물. 추가만 가능 |
| `timeline` | 연표 id → pending, occurred, altered | 분기점 연표의 처리 상태 |
| `idleTurns` | 정수 0~ | 영향력 있는 행동이 없었던 연속 턴 수 |
| `lastRisky` | true, false | 직전 행동이 위험했는지 |
| `omenGiven` | true, false | 죽음의 징후를 서술한 적이 있는지 |
| `summary` | 문장 목록 | 턴마다 한 줄, 60자 이내 |
| `recentTurns` | 최대 5개 | 최근 턴의 원문 |
| `eventLog` | 사건 목록 | 엔딩 연표(END-06)의 재료 |
| `currentSituation`, `currentHints` | 문자열, 문자열 3개 | 지금 유저에게 보이는 상황. 이어하기에 필요 |

`deadNpcIds`, `timeline`, `currentSituation` 등은 코드 검사와 이어하기 때문에 둔다. (🔶 D-30)

누적 요약은 압축하지 않는다. 최대 30턴 × 60자라 1,800자를 넘지 않는다. (🔶 D-25)

## 2. 변경 적용 규칙

진행 모델이 제안하는 `stateChanges`의 형식이다.

```json
[
  { "path": "resources.troops", "op": "add", "value": 150, "reason": "이웃 마을 장정들이 의병에 합류했다" },
  { "path": "relations.npc-xunyu", "op": "add", "value": 5, "reason": "의병을 꾸린 일을 좋게 보았다" },
  { "path": "flags", "op": "append", "value": "고을 사람들을 모아 의병을 꾸렸다", "reason": "유저의 행동" }
]
```

| op | 쓸 수 있는 path |
| --- | --- |
| `add` | `health`, `influence`, `resources.*`, `abilities.*`, `relations.*` |
| `set` | `location` |
| `append` | `flags` |

엔진 코드는 아래 순서로 적용한다.

1. 표에 없는 `path`와 `op`의 조합은 그 변경만 버리고 기록한다.
2. 같은 `path`의 `add`는 합친다.
3. 합친 값이 스테이지의 한 턴 한도를 넘으면 한도로 자르고 기록한다 (H-06).
4. 적용한 값이 `min`~`max`를 벗어나면 범위 안으로 자른다.
5. `npcDeaths`의 인물을 `deadNpcIds`에 더한다.
6. `timelineUpdates`를 `timeline`에 반영하고, 그 사건을 `eventLog`에 더한다.
7. `elapsedMonths`를 날짜에 더하고 나이를 다시 계산한다.
8. `significant`가 참이면 `idleTurns`를 0으로, 아니면 1 늘린다.
9. `turn`을 1 늘리고 `summary`, `recentTurns`, `eventLog`, `currentSituation`, `currentHints`를 갱신한다.

적용된 값은 `appliedChanges`로 돌려주고, 화면에는 제안값이 아니라 이 값을 보여준다.

## 3. 모델 호출의 입출력

호출은 6종이다. 응답은 전부 JSON(LangChain 구조화 출력)이고, 프롬프트에 넣는 내용은 문서 02의 조립 표를 따른다.

| 호출 | 모델 | 언제 |
| --- | --- | --- |
| `inputCheck` | 감독 | 유저가 입력할 때 |
| `opening` | 진행 | 게임을 만들 때 |
| `generate` | 진행 | 입력 검사를 통과했을 때 |
| `verify` | 감독 | `opening`, `generate` 뒤 |
| `endingWrite` | 진행 | 게임이 끝났을 때 |
| `endingCheck` | 감독 | `endingWrite` 뒤 |

엔딩은 쓰는 호출과 검사하는 호출을 나눴다. 자기 글을 자기가 검사하지 않게 하려는 것이다. (🔶 D-28)

### inputCheck (AI-04~06, 20)

```json
{
  "verdict": "notFirstPerson",
  "reason": "조조가 어찌할지는 조조가 정할 일입니다. 당신이 할 일을 말해 주십시오.",
  "intent": { "goal": "조조 휘하에 들어감", "target": "npc-caocao", "type": "politics" },
  "risky": false,
  "violatedRules": ["V-04"]
}
```

| 필드 | 설명 |
| --- | --- |
| `verdict` | `ok`, `notFirstPerson`, `impossible`, `violation` (문서 05의 1절) |
| `reason` | ok가 아닐 때 유저에게 보여줄 세계관 말투의 한 문장. ok면 빈 문자열 |
| `intent` | 목적, 대상(NPC id 또는 null), 유형(`military`, `diplomacy`, `politics`, `scheme`, `personal`) |
| `risky` | 목숨이 위험할 수 있는 행동인지 |
| `violatedRules` | 위반한 규칙 ID |

### opening (AI-03)

```json
{
  "growth": "166년, 당신은 영천의 호족 곽씨 집안에서 둘째로 태어났다. ...",
  "situation": "184년 봄, 태평도를 따르는 무리가 누런 두건을 두르고 들고일어났다. ...",
  "hints": ["...", "...", "..."]
}
```

| 필드 | 설명 |
| --- | --- |
| `growth` | 태어나서 시작 시점까지의 성장 요약 300~500자 (OPEN-01). 출신 설명과 확정 사실에 맞게 쓰고, 새 지표나 사실을 만들지 않는다 |
| `situation` | 첫 분기점의 상황 300~600자. 유저가 결정해야 하는 순간으로 끝난다 |
| `hints` | 행동 예시 3개 |

### generate (AI-07~14)

```json
{
  "outcome": "partial",
  "outcomeReason": "집안의 사병은 있지만 관군 장수에게 아직 이름이 알려지지 않았다",
  "narrative": "당신은 의병을 이끌고 관군 진영을 찾았다. ...",
  "elapsedMonths": 1,
  "events": [{ "title": "관군 진영 방문", "npcId": "npc-caocao" }],
  "npcActions": [{ "npcId": "npc-caocao", "action": "의병을 받아들이되 후방을 맡긴다" }],
  "npcDeaths": [],
  "timelineUpdates": [],
  "stateChanges": [],
  "death": null,
  "nextSituation": "후방에서 군량을 지키던 중 황건적의 별동대가 나타났다. ...",
  "hints": ["...", "...", "..."],
  "summaryNote": "의병을 이끌고 관군에 합류해 후방을 맡았다."
}
```

| 필드 | 설명 |
| --- | --- |
| `outcome` | `success`, `partial`, `fail` (P-06) |
| `outcomeReason` | 판정 근거. 감독 모델만 본다 |
| `narrative` | 결과 서술 300~600자 (P-01). 플레이어 인물은 "당신"으로 부른다 |
| `elapsedMonths` | 흐른 개월 수 0~60. 같은 달에 끝나면 0 (P-02) |
| `events` | 연표에 남길 사건. 없으면 빈 목록 |
| `npcActions` | NPC의 행동, 최대 3개 (P-07) |
| `npcDeaths` | 이번 턴에 죽은 NPC의 id |
| `timelineUpdates` | 이번 턴에 처리한 분기점 사건 (P-05) |
| `stateChanges` | 위 2절의 형식 |
| `death` | 플레이어 인물이 죽으면 `{ "cause": "전사", "detail": "..." }`, 아니면 null |
| `nextSituation` | 다음 상황 100~300자. `death`가 있으면 빈 문자열 |
| `hints` | 1인칭 행동 예시 3개. `death`가 있으면 빈 목록 |
| `summaryNote` | 누적 요약에 붙일 60자 이내의 한 줄 |

### verify (AI-16, 17, 20)

```json
{
  "pass": false,
  "violatedRules": ["P-04"],
  "fixInstruction": "유저가 정하지 않았는데 당신이 관직을 받아들였다고 썼다. 제안까지만 쓸 것",
  "significant": true,
  "deathPlausible": null
}
```

| 필드 | 설명 |
| --- | --- |
| `pass` | 위반이 없으면 true |
| `violatedRules` | 위반한 규칙 ID 목록 |
| `fixInstruction` | 재생성에 넣을 지시. 통과하면 빈 문자열 |
| `significant` | 영향력 있는 행동인지 (E-05, AI-17). 오프닝을 검증할 때는 null |
| `deathPlausible` | `death`가 있을 때만 true 또는 false. false면 `pass`도 false |

### endingWrite (AI-19)

```json
{
  "title": "영천에서 일어난 의병장",
  "summary": "...",
  "eraSummary": "..."
}
```

| 필드 | 설명 |
| --- | --- |
| `title` | 엔딩 제목 (END-02) |
| `summary` | 태어나서 엔딩까지의 생애 요약 400~800자 (END-04) |
| `eraSummary` | 플레이어 인물의 선택으로 시대가 어떻게 흘러갔는지 200~400자 (END-05). 분기점 연표의 처리 상태와 사건 기록만 근거로 쓴다 |

### endingCheck (AI-19, 20)

```json
{
  "pass": true,
  "violatedRules": [],
  "fixInstruction": ""
}
```

엔딩이 안전 규칙, 기록, 확정된 사실과 맞는지만 검사한다. 플레이 평가와 점수는 매기지 않는다.
