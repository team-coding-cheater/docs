# 문서 검사 도구

룰북, 스테이지 패키지, 1인칭 판정 시험 세트가 [엔진 명세서](../engine-spec/00-README.md)의 형식과 서로 맞는지 검사한다. 룰북이나 스테이지를 고친 PR에서는 머지 전에 세 검사를 모두 돌린다.

## 준비

Python 3.8 이상과 PyYAML이 필요하다.

```bash
pip install pyyaml
```

## 실행

`docs/` 폴더에서 실행한다.

```bash
# 1. 룰북: 엔진처럼 규칙을 읽고, 태그·자리표시자·명세서 참조·시대 중립성을 검사
python tools/check_rulebook.py rulebook engine-spec

# 2. 시험 세트: 룰북 예시와 시험 입력의 판정이 서로 맞는지 검사하고 문서 09를 다시 만듦
python tools/check_cases.py rulebook tools/input_cases.yaml engine-spec/09-input-test-cases.md

# 3. 스테이지: 문서 02의 로드 검사, 출신별 게임 생성 모의 실행, 룰북·시험 세트와 대조
python tools/check_stage.py rulebook tools/input_cases.yaml stage-sg-184 stage-kr-1919 stage-uk-1811
```

오류가 없으면 `ERRORS (0)`, `errors=0`이 나오고 종료 코드가 0이다.

## 자동 검사

`rulebook/`, `stage-*/`, `engine-spec/`, `tools/`를 건드린 PR이 `develop`이나 `main`으로 올라오면 GitHub Actions(`.github/workflows/check-content.yml`)가 위 세 검사를 자동으로 돌린다. 하나라도 실패하면 PR에 실패 표시가 뜨고, Actions 탭의 로그에서 어느 검사의 어떤 항목이 틀렸는지 볼 수 있다.

- `input_cases.yaml`을 고치고 2번 명령을 돌리지 않으면 문서 09가 옛 내용으로 남아 실패한다. 2번을 돌려 바뀐 문서 09를 같이 커밋한다.
- 새 스테이지 폴더는 `stage-`로 시작하면 자동 검사에 저절로 포함된다.
- Actions 탭에서 "룰북·스테이지 검사"를 골라 직접 돌릴 수도 있다.

## 파일

| 파일 | 하는 일 |
| --- | --- |
| `check_rulebook.py` | 규칙 줄 파싱(문서 02의 정규식), ID 중복, 태그, `{{자리표시자}}`가 `defaults`에 있는지, 규칙 본문에 특정 시대 이름이 없는지, 엔진 명세서가 가리키는 규칙이 모두 있는지 |
| `check_cases.py` | 시험 입력마다 근거 규칙이 그 판정을 낼 수 있는지, 룰북 예시 문장이 모두 시험 세트에 같은 판정으로 있는지, 스테이지마다 네 판정이 다 있는지 |
| `check_stage.py` | 필수 절, 출생 배경 범위, 지표 한도, 연표 순서, 등장인물 생몰년(살아 있는 인물 금지), 종료 조건, 기본 오프닝. 출신마다 초기 상태를 만들어 한도 안인지 확인 |
| `input_cases.yaml` | 1인칭 판정 시험 입력. 여기를 고친 뒤 2번을 돌리면 문서 09가 갱신된다 |

## 고칠 때

- 시험 입력은 `input_cases.yaml`에서만 고친다. 문서 09는 스크립트가 만드는 파일이라 직접 고치지 않는다.
- 룰북에 예시 문장을 추가하면 같은 문장을 `input_cases.yaml`에도 넣어야 2번 검사를 통과한다.
- 새 스테이지를 추가하면 `input_cases.yaml`의 `stages`에 id, 이름, 시험 전제를 더하고, 3번 명령 끝에 폴더를 붙인다. 스크립트는 고치지 않아도 된다.
- 규칙 본문에 특정 시대의 이름을 쓰면 1번 검사가 막는다. 시대 이름은 `- 예) [스테이지 이름] ...` 형태의 예시에만 쓴다.
