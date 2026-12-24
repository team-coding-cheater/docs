# 영국 산업혁명: 지표

## 기본 지표

모든 출신에 공통인 시작값이다. 출신별 값은 [birth.md](birth.md)의 `initial`이 덮어쓴다.

```yaml
health: 90
influence: 5
resources: { capital: 15, workers: 0, reputation: 15 }
abilities: { engineering: 40, business: 40, oratory: 40 }
```

## 지표 한도

```yaml
health: { label: 건강, min: 0, max: 100, maxDelta: 30 }
influence: { label: 영향력, min: 0, max: 100, maxDelta: 15 }
resources:
  capital: { label: 자본, min: 0, max: 100, maxDelta: 20 }
  workers: { label: 일꾼, min: 0, max: 100000, minStep: 30, gainRate: 0.5, lossRate: 0.8 }
  reputation: { label: 평판, min: 0, max: 100, maxDelta: 15 }
abilities:
  engineering: { label: 기술, min: 0, max: 100, maxDelta: 5 }
  business: { label: 사업 수완, min: 0, max: 100, maxDelta: 5 }
  oratory: { label: 언변, min: 0, max: 100, maxDelta: 5 }
relations: { min: -100, max: 100, maxDelta: 30 }
```
