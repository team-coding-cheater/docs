# 삼국지 · 조조: 지표와 난이도

## 초기 지표

```yaml
health: 90
influence: 15
resources: { troops: 5000, funds: 30, publicSupport: 40 }
abilities: { command: 85, politics: 80, scheming: 85 }
flags:
  - 반동탁 연합에 참가했다
  - 원소가 연합의 맹주로 추대되었다
  - 동탁이 낙양에서 헌제를 쥐고 있다
```

## 지표 한도

```yaml
health: { min: 0, max: 100, maxDelta: 30 }
influence: { min: 0, max: 100, maxDelta: 15 }
resources:
  troops: { label: 병력, min: 0, max: 500000, minStep: 3000, gainRate: 0.5, lossRate: 0.8 }
  funds: { label: 재정, min: 0, max: 100, maxDelta: 20 }
  publicSupport: { label: 민심, min: 0, max: 100, maxDelta: 20 }
abilities:
  command: { label: 통솔, min: 0, max: 100, maxDelta: 5 }
  politics: { label: 정치, min: 0, max: 100, maxDelta: 5 }
  scheming: { label: 지략, min: 0, max: 100, maxDelta: 5 }
relations: { min: -100, max: 100, maxDelta: 30 }
```

## 난이도

```yaml
# 🔶 D-06
easy:
  resourceRate: 1.2
  guide: 근거가 비슷하면 유저에게 유리하게 판정한다. 적대 인물은 먼저 공격하는 일이 드물다.
normal:
  resourceRate: 1.0
  guide: 근거에 따라 중립적으로 판정한다. 적대 인물은 자기 이익에 맞으면 움직인다.
hard:
  resourceRate: 0.8
  guide: 근거가 부족하면 실패로 판정한다. 적대 인물은 유저의 약점을 적극적으로 노린다.
```
