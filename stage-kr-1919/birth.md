# 일제강점기: 출생 배경

## 출생 배경

세 출신 모두 1919년 3월에는 경성에서 신식 학교에 다니고 있다.

```yaml
recommended: { gender: male, originId: pyongyang-merchant, birthYear: 1900 }
birthYears: { min: 1894, max: 1904 }
names:
  male: [한석주, 이문규, 박태진, 최용하, 정인수]
  female: [한경애, 이순옥, 박은실, 최덕희, 정명순]
origins:
  - id: pyongyang-merchant
    label: 평양의 상인 집안
    location: 경성
    description: 평양에서 비단과 곡물을 사고팔아 재물을 모은 집안이다. 경성으로 유학 와 신식 학교에 다니고, 집에서 학비를 넉넉히 보내 준다. 평양 상인들 사이에 아버지의 이름이 알려져 있다.
    initial:
      influence: 8
      resources: { funds: 50, network: 30 }
    flags:
      - 경성의 신식 학교에 다니고 있다
      - 집안이 평양 상인들과 거래가 많다
  - id: honam-landlord
    label: 전라도의 지주 집안
    location: 경성
    description: 전라도에 땅이 많아 재산은 넉넉하지만, 땅을 지키려면 총독부와 관계를 끊을 수 없는 처지다. 경성으로 유학 와 신식 학교에 다닌다.
    initial:
      influence: 8
      resources: { funds: 65, network: 20, reputation: 15 }
    flags:
      - 경성의 신식 학교에 다니고 있다
      - 집안이 많은 소작농을 거느린다
  - id: gyeongseong-yangban
    label: 경성의 몰락한 양반 집안
    location: 경성
    description: 대대로 벼슬을 하던 집안이지만 나라를 빼앗긴 뒤 가세가 기울었다. 어려서 한학을 익혔고, 지금은 신식 학교에 다닌다. 아버지의 옛 동료들이 장안 곳곳에 있다.
    initial:
      resources: { funds: 10, network: 35, reputation: 25 }
      abilities: { knowledge: 55 }
    flags:
      - 경성의 신식 학교에 다니고 있다
      - 한문과 옛 예법을 익혔다
```
