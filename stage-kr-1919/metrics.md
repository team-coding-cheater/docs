# 일제강점기: 지표

## 기본 지표

모든 출신에 공통인 시작값이다. 출신별 값은 [birth.md](birth.md)의 `initial`이 덮어쓴다.

```yaml
health: 90
influence: 5
resources: { funds: 20, network: 15, reputation: 10 }
abilities: { knowledge: 45, persuasion: 40, courage: 40 }
```

## 지표 한도

```yaml
health: { label: 건강, min: 0, max: 100, maxDelta: 30 }
influence: { label: 영향력, min: 0, max: 100, maxDelta: 15 }
resources:
  funds: { label: 자금, min: 0, max: 100, maxDelta: 20 }
  network: { label: 인맥, min: 0, max: 100, maxDelta: 15 }
  reputation: { label: 명성, min: 0, max: 100, maxDelta: 15 }
abilities:
  knowledge: { label: 학식, min: 0, max: 100, maxDelta: 5 }
  persuasion: { label: 언변, min: 0, max: 100, maxDelta: 5 }
  courage: { label: 담력, min: 0, max: 100, maxDelta: 5 }
relations: { min: -100, max: 100, maxDelta: 30 }
```
