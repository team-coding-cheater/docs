# 04. 상태 데이터와 모델 입출력

엔진이 주고받는 데이터 형식이다. 필드 이름은 camelCase(🔶 D-27)이고, 화면에 나가는 문장은 한국어 문자열이다. 예시 값은 형식 설명용이다.

## 1. 게임 상태 (GameState)

메인 서버가 저장하고 턴마다 엔진에 통째로 보낸다. 메인 서버는 내용을 건드리지 않고 엔진이 돌려준 그대로 저장한다.

```json
{
  "gameId": "g-0001",
  "stageId": "sg-caocao-190",
  "stageVersion": "0.2.0",
  "rulebookVersion": "1.0.0",
  "difficulty": "normal",
  "status": "playing",
  "endReason": null,
  "deathCause": null,
  "turn": 2,
  "date": { "year": 190, "month": 4 },
  "location": "산조",
  "age": 35,
  "health": 88,
  "influence": 22,
  "resources": { "troops": 5800, "funds": 28, "publicSupport": 42 },
  "abilities": { "command": 85, "politics": 80, "scheming": 85 },
  "relations": { "npc-yuanshao": 45, "npc-xiahoudun": 90 },
  "flags": ["반동탁 연합에 참가했다", "원소에게 공동 출병을 약속받았다"],
  "deadNpcIds": [],
  "timeline": { "tl-changan": "occurred", "tl-dongzhuo": "pending" },
  "idleTurns": 0,
  "lastRisky": false,
  "omenGiven": false,
  "stats": { "peakInfluence": 22, "significantTurns": 2 },
  "tendencyTags": { "military": 1, "diplomacy": 1 },
  "summary": ["원소를 설득해 공동 출병을 약속받았다."],
  "recentTurns": [
    { "turn": 1, "userInput": "원소를 설득한다", "outcome": "partial", "narrative": "..." }
  ],
  "eventLog": [
    { "turn": 1, "date": { "year": 190, "month": 2 }, "title": "장안 천도", "major": true }
  ],
  "currentSituation": "원소가 출병 날짜를 미루고 있다. ...",
  "currentHints": ["...", "...", "..."]
}
```

`relations`와 `timeline`은 예시라서 일부만 적었다. 실제로는 스테이지의 모든 등장인물과 연표 사건이 들어간다.

| 필드 | 타입·범위 | 설명 |
| --- | --- | --- |
| `gameId`, `stageId` | 문자열 | 생성 때 정하고 바꾸지 않음. 룰북의 worldId, characterId를 `stageId` 하나로 합쳤다 |
| `stageVersion`, `rulebookVersion` | 문자열 | 진행 중 버전 고정 |
| `difficulty` | easy, normal, hard | 생성 때 정함 |
| `status` | playing, ended | CREATING, PAUSED 같은 세션 상태(문서 01)는 메인 서버가 따로 관리 |
| `endReason` | null, death, influenceLost, turnLimit | 종료 사유 |
| `deathCause` | null, 문자열 | 유저 인물의 사인. `death.cause`를 저장 |
| `turn` | 정수 0~ | 지금까지 소모한 턴 수 |
| `date` | `year`, `month` | 년·월 단위 (🔶 D-26). 기원전은 음수이고 0년은 없음 |
| `location` | 문자열 | 현재 장소 |
| `age` | 정수 | 시작 나이 + 지난 연도 수 |
| `health`, `influence` | 0~100 | 건강이 0이면 죽음 |
| `resources`, `abilities` | 숫자 | 항목은 스테이지의 "초기 지표"를 따름 |
| `relations` | NPC id → -100~100 | |
| `flags` | 문장 목록 | 확정된 사실. 추가만 가능 |
| `deadNpcIds` | NPC id 목록 | 사망한 등장인물. 추가만 가능 |
| `timeline` | 연표 id → pending, occurred, altered | 고정 연표의 처리 상태 |
| `idleTurns` | 정수 0~ | 영향력 있는 행동이 없었던 연속 턴 수 |
| `lastRisky` | true, false | 직전 행동이 위험했는지 |
| `omenGiven` | true, false | 죽음의 징후를 서술한 적이 있는지 |
| `stats` | 객체 | 점수 계산용. 최고 영향력, 영향력 있는 턴 수 |
| `tendencyTags` | 태그 → 횟수 | 칭호(AI-17)용 |
| `summary` | 문장 목록 | 턴마다 한 줄, 60자 이내 |
| `recentTurns` | 최대 5개 | 최근 턴의 원문 |
| `eventLog` | 사건 목록 | 연표(END-05)와 엔딩의 재료 |
| `currentSituation`, `currentHints` | 문자열, 문자열 3개 | 지금 유저에게 보이는 상황. 이어하기에 필요 |

`deadNpcIds`, `timeline`, `currentSituation` 등은 원래 룰북의 상태 표에 없었다. 코드 검사와 이어하기 때문에 추가했다. (🔶 D-30)

누적 요약은 압축하지 않는다. 최대 30턴 × 60자라 1,800자를 넘지 않는다. (🔶 D-25)

## 2. 변경 적용 규칙

진행 모델이 제안하는 `stateChanges`의 형식이다.

```json
[
  { "path": "resources.troops", "op": "add", "value": 800, "reason": "지역 호족이 병사를 대주었다" },
  { "path": "relations.npc-yuanshao", "op": "add", "value": 5, "reason": "출병 제안을 받아들였다" },
  { "path": "flags", "op": "append", "value": "하후돈을 선봉으로 임명했다", "reason": "유저의 명령" }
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
8. `significant`가 참이면 `idleTurns`를 0으로, 아니면 1 늘린다. `stats`도 갱신한다.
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
| `endingEval` | 감독 | `endingWrite` 뒤 |

엔딩은 쓰는 호출과 평가하는 호출을 나눴다. 자기 글을 자기가 채점하지 않게 하려는 것이다. (🔶 D-28)

### inputCheck (AI-02, 03, 18)

```json
{
  "verdict": "ok",
  "reason": "",
  "intent": { "goal": "공동 출병 약속", "target": "npc-yuanshao", "type": "diplomacy" },
  "risky": false,
  "violatedRules": []
}
```

| 필드 | 설명 |
| --- | --- |
| `verdict` | `ok`, `impossible`, `violation` |
| `reason` | impossible일 때 유저에게 보여줄 세계관 말투의 한 문장. 나머지는 빈 문자열 |
| `intent` | 목적, 대상(NPC id 또는 null), 유형(`military`, `diplomacy`, `politics`, `scheme`, `personal`) |
| `risky` | 목숨이 위험할 수 있는 행동인지 |
| `violatedRules` | 위반한 규칙 ID |

### opening (AI-19)

```json
{
  "situation": "190년 봄, 산조의 연합군 진영에는 ...",
  "hints": ["...", "...", "..."]
}
```

`situation`은 300~600자다.

### generate (AI-04~11)

```json
{
  "outcome": "partial",
  "outcomeReason": "관계는 좋지만 원소에게 병력을 잃을 위험이 크다",
  "narrative": "원소는 당신의 말을 끝까지 들었다. ...",
  "elapsedMonths": 2,
  "events": [{ "title": "공동 출병 약속", "npcId": "npc-yuanshao" }],
  "npcActions": [{ "npcId": "npc-yuanshao", "action": "출병을 약속하고 날짜는 미룬다" }],
  "npcDeaths": [],
  "timelineUpdates": [{ "id": "tl-changan", "status": "occurred" }],
  "stateChanges": [],
  "death": null,
  "nextSituation": "한 달이 지나도록 원소의 군대는 움직이지 않는다. ...",
  "hints": ["...", "...", "..."],
  "tags": ["diplomacy"],
  "summaryNote": "원소를 설득해 공동 출병을 약속받았다."
}
```

| 필드 | 설명 |
| --- | --- |
| `outcome` | `success`, `partial`, `fail` (P-06) |
| `outcomeReason` | 판정 근거. 감독 모델만 본다 |
| `narrative` | 결과 서술 300~600자 (P-01) |
| `elapsedMonths` | 흐른 개월 수 0~60. 같은 달에 끝나면 0 (P-02) |
| `events` | 연표에 남길 사건. 없으면 빈 목록 |
| `npcActions` | NPC의 행동, 최대 3개 (P-07) |
| `npcDeaths` | 이번 턴에 죽은 NPC의 id |
| `timelineUpdates` | 이번 턴에 처리한 고정 연표 사건 (P-05) |
| `stateChanges` | 위 2절의 형식 |
| `death` | 유저 인물이 죽으면 `{ "cause": "전사", "detail": "..." }`, 아니면 null |
| `nextSituation` | 다음 상황 100~300자. `death`가 있으면 빈 문자열 |
| `hints` | 행동 예시 3개. `death`가 있으면 빈 목록 |
| `tags` | 성향 태그. `intent.type`과 같은 값을 쓴다 |
| `summaryNote` | 누적 요약에 붙일 60자 이내의 한 줄 |

### verify (AI-13, 18)

```json
{
  "pass": false,
  "violatedRules": ["H-06"],
  "fixInstruction": "병력이 두 배로 늘 근거가 없다. 증가 폭을 줄일 것",
  "significant": true,
  "deathPlausible": null
}
```

| 필드 | 설명 |
| --- | --- |
| `pass` | 위반이 없으면 true |
| `violatedRules` | 위반한 규칙 ID 목록 |
| `fixInstruction` | 재생성에 넣을 지시. 통과하면 빈 문자열 |
| `significant` | 영향력 있는 행동인지 (E-05). 오프닝을 검증할 때는 null |
| `deathPlausible` | `death`가 있을 때만 true 또는 false. false면 `pass`도 false |

### endingWrite (AI-15~17)

```json
{
  "typeId": "end-founder",
  "title": "새 시대를 연 승상",
  "summary": "...",
  "comparison": "...",
  "honorific": "난세의 설계자"
}
```

| 필드 | 설명 |
| --- | --- |
| `typeId` | 스테이지의 엔딩 유형 id (END-07, P-08) |
| `title` | 엔딩 제목 (END-02) |
| `summary` | 생애 요약 400~800자 (END-04) |
| `comparison` | 실제 역사와 다른 점 200~400자 (AI-16) |
| `honorific` | 칭호 (AI-17, END-08) |

### endingEval

```json
{
  "pass": true,
  "violatedRules": [],
  "fixInstruction": "",
  "quality": { "plausibility": 8, "characterFit": 7, "consistency": 9, "creativity": 6 },
  "comment": "외교로 시간을 번 선택이 일관되게 이어졌다."
}
```

`quality`는 개연성, 인물다움, 일관성, 창의성 네 항목이고 각각 0~10 정수다. 점수 계산은 문서 05를 본다.
