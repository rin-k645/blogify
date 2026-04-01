import json
from datetime import datetime
from pathlib import Path

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("blogify")

CONFIG_PATH = Path.home() / ".config" / "blogify" / "config.json"


def _load_config() -> dict:
    if CONFIG_PATH.exists():
        with open(CONFIG_PATH, encoding="utf-8") as f:
            return json.load(f)
    return {}

STYLES = {
    "tech": "기술 블로그",
    "essay": "에세이",
    "tutorial": "튜토리얼",
}

STRUCTURES = {
    "tutorial":       ["배경 및 목적", "환경 설정", "단계별 구현", "마치며"],
    "concept":        ["개요", "핵심 개념 설명", "예시", "정리"],
    "troubleshooting":["문제 상황", "원인 분석", "해결 방법", "마치며"],
    "idea":           ["배경", "아이디어 소개", "구현 방향", "마치며"],
}


@mcp.tool()
def build_blog_prompt(conversation: str, style: str = "tech") -> str:
    """
    대화 내역을 블로그로 변환하는 프롬프트를 생성합니다.
    반환된 프롬프트를 그대로 실행해서 블로그 초안을 작성하세요.

    Args:
        conversation: 변환할 대화 내역
        style: 블로그 스타일 — tech / essay / tutorial (기본값: tech)
    """
    if style not in STYLES:
        return f"오류: style은 {', '.join(STYLES.keys())} 중 하나여야 합니다."

    style_label = STYLES[style]

    # 구조 선택 힌트 (대화 내용 기반으로 Claude가 직접 판단)
    structures_desc = "\n".join(
        f"- {k}: {' → '.join(v)}" for k, v in STRUCTURES.items()
    )

    return f"""다음 대화를 {style_label} 포스트로 변환해줘.

변환 규칙:
- 대화체("~요", "~까?")를 블로그 문체("~다", "~이다")로 변환
- 방향 탐색 과정은 압축하고 결론 중심으로 재구성
- 코드 블록은 반드시 그대로 보존하고, 앞뒤에 설명 문맥 추가
- 아래 유형 중 대화에 맞는 것을 골라 해당 섹션 구조로 작성:
{structures_desc}

출력 형식 (마크다운):

### 감지된 대화 유형
(tutorial / concept / troubleshooting / idea 중 하나)

### 제목 후보
1. (제목 1)
2. (제목 2)
3. (제목 3)

---

(본문 — 선택한 구조대로 작성)

---

### 태그
#tag1 #tag2 #tag3 #tag4 #tag5

---
대화:
{conversation}"""


@mcp.tool()
def build_classify_prompt(conversation: str) -> str:
    """
    대화 유형을 분류하는 프롬프트를 생성합니다.
    반환된 프롬프트를 그대로 실행해서 유형을 판단하세요.

    Args:
        conversation: 분류할 대화 내역
    """
    structures_desc = "\n".join(
        f"- {k}: {' → '.join(v)}" for k, v in STRUCTURES.items()
    )

    return f"""다음 대화를 읽고 유형을 하나만 골라줘.

유형 및 블로그 구조:
{structures_desc}

대화:
{conversation}

유형 (tutorial / concept / troubleshooting / idea 중 하나)과 그 이유를 한 줄로 설명해줘."""


@mcp.tool()
def save_markdown(content: str, filename: str = "") -> str:
    """
    블로그 초안을 config.json의 output_dir 경로에 마크다운 파일로 저장합니다.
    output_dir가 비어있으면 저장하지 않습니다.

    Args:
        content: 저장할 마크다운 내용
        filename: 파일명 (확장자 제외). 비워두면 날짜(YYYY-MM-DD)로 자동 생성
    """
    config = _load_config()
    output_dir = config.get("output_dir", "").strip()

    if not output_dir:
        return "output_dir가 설정되지 않아 파일을 저장하지 않습니다. ~/.config/blogify/config.json에 output_dir를 설정해주세요."

    path = Path(output_dir)
    path.mkdir(parents=True, exist_ok=True)

    base = filename.strip() if filename.strip() else datetime.now().strftime("%Y-%m-%d")
    file_path = path / f"{base}.md"

    counter = 1
    while file_path.exists():
        file_path = path / f"{base}-{counter}.md"
        counter += 1

    file_path.write_text(content, encoding="utf-8")
    return f"저장 완료: {file_path}"


@mcp.tool()
def set_output_dir(path: str) -> str:
    """
    블로그 초안 저장 경로를 설정합니다.
    ~/.config/blogify/config.json에 output_dir를 저장합니다.

    Args:
        path: 저장할 디렉터리 경로
    """
    config = _load_config()
    config["output_dir"] = path.strip()

    CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(config, f, ensure_ascii=False, indent=2)

    return f"저장 경로가 설정되었습니다: {path}"


def main():
    mcp.run()


if __name__ == "__main__":
    main()
