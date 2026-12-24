# 삼국지: 지표

## 기본 지표

모든 출신에 공통인 시작값이다. 출신별 값은 [birth.md](birth.md)의 `initial`이 덮어쓴다.

```yaml
health: 90
influence: 5
resources: { troops: 0, funds: 20, publicSupport: 30 }
abilities: { command: 40, politics: 40, scheming: 40 }
```

## 지표 한도

```yaml
health: { label: 건강, min: 0, max: 100, maxDelta: 30 }
influence: { label: 영향력, min: 0, max: 100, maxDelta: 15 }
resources:
  troops: { label: 병력, min: 0, max: 500000, minStep: 200, gainRate: 0.5, lossRate: 0.8 }
  funds: { label: 재정, min: 0, max: 100, maxDelta: 20 }
  publicSupport: { label: 민심, min: 0, max: 100, maxDelta: 20 }
abilities:
  command: { label: 통솔, min: 0, max: 100, maxDelta: 5 }
  politics: { label: 정치, min: 0, max: 100, maxDelta: 5 }
  scheming: { label: 지략, min: 0, max: 100, maxDelta: 5 }
relations: { min: -100, max: 100, maxDelta: 30 }
```
