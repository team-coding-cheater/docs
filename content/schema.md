# 데이터 스키마

> 테이블을 바꾸면 이 문서도 같은 PR에서 고친다. 지금 있는 내용은 쓰는 법을 보여 주는 예시다.

```mermaid
erDiagram
    USERS ||--o{ POSTS : writes
    USERS {
        int id PK
        string email
    }
    POSTS {
        int id PK
        int user_id FK
        string title
    }
```

## users (예시)

| 컬럼 | 타입 | 설명 |
|---|---|---|
| id | int | 기본키 |
| email | string | 로그인 이메일 |
