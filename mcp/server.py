import os
import anthropic
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("blogify")

STYLES = {
    "tech": "기술 블로그",
    "essay": "에세이",
    "tutorial": "튜토리얼",
}

STRUCTURES = {
    "tutorial": ["배경 및 목적", "환경 설정", "단계별 구현", "마치며"],
    "concept":  ["개요", "핵심 개념 설명", "예시", "정리"],
    "troubleshooting": ["문제 상황", "원인 분석", "해결 방법", "마치며"],
    "idea":     ["배경", "아이디어 소개", "구현 방향", "마치며"],
}

CLASSIFY_PROMPT = """다음 대화를 읽고 유형을 하나만 골라줘.

유형:
- tutorial: 특정 기술/도구의 사용법을 단계별로 배우는 대화
- concept: 개념이나 이론을 이해하는 대화
- troubleshooting: 오류나 문제를 해결하는 대화
- idea: 아이디어를 탐색하거나 기획하는 대화

대화:
{conversation}

유형 (tutorial / concept / troubleshooting / idea 중 하나만):"""

CONVERT_PROMPT = """다음 대화를 {style} 포스트로 변환해줘.

변환 규칙:
- 대화체("~요", "~까?")를 블로그 문체("~다", "~이다")로 변환
- 방향 탐색 과정은 압축하고 결론 중심으로 재구성
- 코드 블록은 반드시 그대로 보존하고, 앞뒤에 설명 문맥 추가
- 글 구조는 다음 섹션으로 구성: {sections}

출력 형식 (마크다운):

### 제목 후보
1. (제목 1)
2. (제목 2)
3. (제목 3)

---

(본문 — 위 섹션 구조대로 작성)

---

### 태그
#tag1 #tag2 #tag3 #tag4 #tag5

---
대화:
{conversation}"""


def get_claude_client() -> anthropic.Anthropic:
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise ValueError("ANTHROPIC_API_KEY 환경변수가 설정되지 않았습니다.")
    return anthropic.Anthropic(api_key=api_key)


def classify_conversation(client: anthropic.Anthropic, conversation: str) -> str:
    response = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=20,
        messages=[{"role": "user", "content": CLASSIFY_PROMPT.format(conversation=conversation)}],
    )
    result = response.content[0].text.strip().lower()
    return result if result in STRUCTURES else "idea"


@mcp.tool()
def convert_to_blog(conversation: str, style: str = "tech") -> str:
    """
    Claude 대화 내역을 블로그 포스트 초안으로 변환합니다.

    Args:
        conversation: 변환할 대화 내역 (전체 텍스트)
        style: 블로그 스타일 — tech(기술블로그) / essay(에세이) / tutorial(튜토리얼), 기본값 tech
    """
    if style not in STYLES:
        return f"style은 {', '.join(STYLES.keys())} 중 하나여야 합니다."

    client = get_claude_client()

    conv_type = classify_conversation(client, conversation)
    sections = " → ".join(STRUCTURES[conv_type])

    response = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=4096,
        messages=[{
            "role": "user",
            "content": CONVERT_PROMPT.format(
                style=STYLES[style],
                sections=sections,
                conversation=conversation,
            ),
        }],
    )

    body = response.content[0].text.strip()
    return f"**감지된 대화 유형**: {conv_type}\n\n{body}"


@mcp.tool()
def classify_only(conversation: str) -> str:
    """
    대화 유형만 분류합니다. 변환 전에 유형을 미리 확인할 때 사용합니다.

    Args:
        conversation: 분류할 대화 내역
    """
    client = get_claude_client()
    conv_type = classify_conversation(client, conversation)
    sections = " → ".join(STRUCTURES[conv_type])
    return f"유형: **{conv_type}**\n구조: {sections}"


if __name__ == "__main__":
    mcp.run()
