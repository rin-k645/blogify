---
description: Claude 대화를 블로그 포스트 초안으로 변환 (style: tech/essay/tutorial)
---

`build_blog_prompt` 툴을 호출해서 프롬프트를 받은 뒤, 그 프롬프트대로 블로그 초안을 작성해줘.

인자가 없으면 현재 대화 전체를 변환 대상으로 사용해.

블로그 초안 작성이 끝나면 반드시 `save_markdown` 툴을 호출해줘.
- content: 방금 작성한 블로그 초안 전체 (마크다운)
- filename: 제목 후보 1번을 슬러그 형태로 변환한 값 (공백→하이픈, 영문 소문자. 한글은 그대로 사용)

`save_markdown`이 "저장하지 않습니다"를 반환하면 별도 안내 없이 넘어가고, 파일 경로를 반환하면 사용자에게 저장 위치를 알려줘.

$ARGUMENTS
