# Blogify

Claude와 나눈 대화를 블로그 포스트 초안으로 자동 변환해주는 Claude Code 플러그인.

대화 유형을 자동으로 분류하고, 대화체를 블로그 문체로 변환해 마크다운 파일로 저장합니다. 별도 API 키 없이 Claude Code만으로 동작합니다.

---

## 주요 기능

- **블로그 초안 자동 생성** — `/blogify:blog` 한 번으로 현재 대화를 블로그 포스트로 변환합니다. 제목 후보 3개와 태그를 함께 제시합니다.
- **대화 유형 자동 분류** — 대화 내용을 tutorial / concept / troubleshooting / idea 중 하나로 분류하고, 유형에 맞는 글 구조를 적용합니다.
- **마크다운 파일 저장** — 저장 경로를 설정하면 초안이 자동으로 파일로 저장됩니다. 파일명은 제목을 슬러그로 변환해 생성되며, 중복 시 `-1`, `-2`로 처리합니다.
- **스타일 선택** — tech(기술 블로그) / essay(에세이) / tutorial(튜토리얼) 중 원하는 문체를 지정할 수 있습니다.

---

## 요구 사항

- [Claude Code](https://claude.ai/code)
- [uv](https://docs.astral.sh/uv/) 0.4 이상
- Python 3.10 이상

---

## 설치 방법

Claude Code에서 아래 두 명령어를 순서대로 실행하세요.

```
/plugin marketplace add rin-k645/blogify
```

```
/plugin install blogify@blogify
```

---

## 사용 방법

### 1. 초기 설정 (선택)

블로그 초안을 파일로 저장하려면 저장 경로를 먼저 지정하세요.

```
/blogify:setup
```

경로를 입력하면 `~/.config/blogify/config.json`에 저장됩니다. 설정하지 않아도 화면에 초안이 출력됩니다.

### 2. 블로그 초안 변환

현재 대화를 블로그 포스트 초안으로 변환합니다.

```
/blogify:blog
```

스타일을 지정하려면 인자를 추가합니다.

```
/blogify:blog style=essay
```

| style | 설명 |
|-------|------|
| `tech` (기본값) | 기술 블로그 |
| `essay` | 에세이 |
| `tutorial` | 튜토리얼 |

### 3. 대화 유형 분류

현재 대화의 유형을 분류합니다. `/blogify:blog`는 내부적으로 유형을 자동 감지하지만, 변환 전에 미리 확인하고 싶을 때 사용합니다.

```
/blogify:classify
```

| 유형 | 섹션 구조 |
|------|-----------|
| `tutorial` | 배경 및 목적 → 환경 설정 → 단계별 구현 → 마치며 |
| `concept` | 개요 → 핵심 개념 설명 → 예시 → 정리 |
| `troubleshooting` | 문제 상황 → 원인 분석 → 해결 방법 → 마치며 |
| `idea` | 배경 → 아이디어 소개 → 구현 방향 → 마치며 |

---

## 생성되는 초안 형식

````markdown
### 감지된 대화 유형
troubleshooting

### 제목 후보
1. ClickHouse 클러스터에서 데이터 삭제할 때 ALTER DELETE vs DROP PARTITION
2. ClickHouse에서 잘못 적재된 데이터를 지우는 두 가지 방법
3. DROP PARTITION이 ALTER DELETE보다 빠른 이유

---

## 문제 상황

ClickHouse 클러스터 환경에서 잘못 적재된 데이터를 삭제해야 했다.
MySQL처럼 `DELETE FROM ... WHERE ...`을 날렸더니 클러스터 전체에 적용되지 않았다.
`DELETE FROM`은 `ON CLUSTER`를 지원하지 않아 단일 노드에만 적용되기 때문이다.

## 원인 분석

ClickHouse는 데이터를 파트(Part) 단위로 저장한다. 특정 행을 골라서 삭제하려면
해당 파트 전체를 읽어 조건에 맞는 행을 제외한 뒤 새 파트로 재작성해야 한다.
이 방식을 Mutation이라고 하며, I/O 비용이 높고 비동기로 처리된다.

## 해결 방법

삭제 패턴에 따라 방법을 나눠 사용한다.

**날짜 단위로 통째로 재처리할 때 → DROP PARTITION:**

```sql
ALTER TABLE local.user_events_local ON CLUSTER my_cluster
DROP PARTITION '20260318';
```

**특정 조건의 행만 골라서 삭제할 때 → ALTER DELETE:**

```sql
ALTER TABLE local.user_events_local ON CLUSTER my_cluster
DELETE WHERE user_id = 12345
SETTINGS mutations_sync = 2;
```

## 마치며

방법 선택 기준은 데이터 양이 아니라 삭제 패턴이다.
파티션 단위로 통째로 교체할 수 있으면 DROP PARTITION, 조건부 삭제가 필요하면 ALTER DELETE.
결국 보정 방식의 선택은 테이블 설계 단계에서 이미 결정된다.

---

### 태그
#ClickHouse #데이터베이스 #백엔드 #데이터엔지니어링 #트러블슈팅
````

---

## 동작 방식

MCP 서버가 변환 프롬프트만 생성해서 반환하면, Claude Code가 그 프롬프트를 받아 직접 실행합니다. Claude API를 별도로 호출하지 않아 추가 API 키나 비용이 필요 없습니다.

```
/blogify:blog 실행
  → build_blog_prompt 툴 호출 → 변환 프롬프트 반환
  → Claude Code가 블로그 초안 생성
  → save_markdown 툴 호출 → 파일 저장 (경로 설정 시)
```

---

## 주의 사항

- **저장 경로 미설정 시** — 초안은 화면에만 출력되고 파일로 저장되지 않습니다.
- **생성된 글 검토 필요** — 자동 변환된 초안은 반드시 사람이 검토한 뒤 발행하세요.
- **대화 길이** — 대화가 너무 짧으면 글 구조가 빈약하게 생성될 수 있습니다.
- **세션 종료 전 실행 필요** — `/blogify:blog`는 현재 열린 세션의 대화를 변환합니다. 세션을 닫으면 대화 내역이 사라지므로, 반드시 세션을 닫기 전에 실행하세요.
- **주제가 여러 개인 대화** — 대화에 주제가 여러 개 섞여 있으면 가장 비중이 큰 주제 중심으로 작성되거나 초점이 흐린 글이 생성될 수 있습니다. 주제 단위로 대화를 직접 잘라 인자로 전달하는 것을 권장합니다.

---

## 라이선스

MIT License
