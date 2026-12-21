# 영국 산업혁명: 출생 배경

## 출생 배경

```yaml
recommended: { gender: male, originId: manchester-mill, birthYear: 1792 }
birthYears: { min: 1786, max: 1796 }
names:
  male: [토머스 웹, 윌리엄 크로스, 존 애시턴, 제임스 펠, 헨리 브룩]
  female: [메리 웹, 앤 크로스, 엘리자 애시턴, 세라 펠, 해나 브룩]
origins:
  - id: manchester-mill
    label: 맨체스터의 면직 공장주 집안
    location: 맨체스터
    description: 아버지가 방적 공장 하나를 운영한다. 돈은 있지만 지주와 귀족들에게는 벼락부자로 낮춰 보이고, 기계를 부수는 무리의 표적이 될 수 있다.
    initial:
      influence: 10
      resources: { capital: 50, workers: 150 }
      abilities: { business: 50 }
    flags:
      - 집안이 맨체스터에서 방적 공장을 운영한다
  - id: nottingham-knitter
    label: 노팅엄의 양말 편직공 집안
    location: 노팅엄
    description: 대대로 편직기로 양말을 짜 왔지만 일감과 품삯이 줄고 있다. 가난하지만 이웃 편직공들과 끈끈하게 얽혀 있다.
    initial:
      resources: { capital: 5, reputation: 25 }
      abilities: { oratory: 50 }
    flags:
      - 이웃 편직공들과 오래 알고 지냈다
  - id: newcastle-engine
    label: 뉴캐슬 탄광의 기관 정비공 집안
    location: 뉴캐슬
    description: 아버지는 탄광의 증기 양수기를 돌보는 기관사다. 어려서부터 기계를 만지며 자랐고, 근처 탄광의 기관사들과 안면이 있다.
    initial:
      resources: { capital: 10 }
      abilities: { engineering: 60 }
    relations: { npc-stephenson: 10 }
    flags:
      - 탄광의 증기 기관을 다룰 줄 안다
```
