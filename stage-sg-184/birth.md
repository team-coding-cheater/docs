# 삼국지: 출생 배경

## 출생 배경

```yaml
recommended: { gender: male, originId: yingchuan-gentry, birthYear: 166 }
birthYears: { min: 159, max: 169 }
names:
  male: [곽윤, 진도, 서문강, 정유, 양숙]
  female: [곽령, 진화, 서문혜, 정아, 양완]
origins:
  - id: yingchuan-gentry
    label: 예주 영천군의 지방 호족 집안
    location: 영천
    description: 관직은 없지만 집안에 땅과 사병이 있고, 고을 사람들의 신망을 얻고 있다. 영천은 학자가 많이 나는 고장이다.
    initial:
      influence: 10
      resources: { troops: 300, funds: 40, publicSupport: 40 }
      abilities: { command: 45 }
    relations: { npc-xunyu: 10 }
    flags:
      - 집안에 사병 수백 명이 있다
  - id: chenliu-scholar
    label: 연주 진류군의 몰락한 관리 집안
    location: 진류
    description: 할아버지가 지방 관리였으나 당고의 화 이후 집안이 기울었다. 재물은 적지만 책과 선비들 사이의 인맥이 남아 있다.
    initial:
      influence: 8
      resources: { funds: 15 }
      abilities: { politics: 55, scheming: 50 }
    flags:
      - 집안이 당고의 화로 벼슬길이 막혔다
  - id: xuzhou-merchant
    label: 서주 하비국의 상인 집안
    location: 하비
    description: 소금과 곡식을 사고팔아 재물을 모은 집안이다. 돈은 넉넉하지만 선비들에게는 장사꾼이라고 낮춰 보인다.
    initial:
      influence: 6
      resources: { troops: 100, funds: 70, publicSupport: 25 }
    flags:
      - 집안이 서주 곳곳에 거래처를 두고 있다
```
