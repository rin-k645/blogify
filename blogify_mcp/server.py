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


def _save_config(config: dict) -> None:
    CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(config, f, ensure_ascii=False, indent=2)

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

    _save_config(config)
    return f"저장 경로가 설정되었습니다: {path}"


@mcp.tool()
def set_tistory_config(access_token: str, blog_name: str) -> str:
    """
    티스토리 발행에 필요한 설정을 저장합니다.
    Access Token은 티스토리 앱 등록 후 OAuth 인증으로 발급받습니다.

    Args:
        access_token: 티스토리 OAuth Access Token
        blog_name: 티스토리 블로그 이름 (예: myblog → myblog.tistory.com)
    """
    config = _load_config()
    config["tistory"] = {
        "access_token": access_token.strip(),
        "blog_name": blog_name.strip(),
    }
    _save_config(config)
    return f"티스토리 설정이 저장되었습니다. 블로그: {blog_name.strip()}.tistory.com"


@mcp.tool()
def publish_to_tistory(
    title: str,
    content: str,
    tags: str = "",
    visibility: int = 0,
    category_id: str = "",
) -> str:
    """
    블로그 초안을 티스토리에 발행합니다.
    set_tistory_config로 먼저 Access Token과 블로그 이름을 설정해야 합니다.

    Args:
        title: 포스트 제목
        content: 포스트 본문 (마크다운)
        tags: 태그 (콤마로 구분, 예: "python,claude,ai")
        visibility: 발행 상태 (0=비공개, 3=공개). 기본값 0
        category_id: 카테고리 ID (비워두면 미분류)
    """
    import urllib.parse
    import urllib.request

    import markdown2

    config = _load_config()
    tistory = config.get("tistory", {})
    access_token = tistory.get("access_token", "").strip()
    blog_name = tistory.get("blog_name", "").strip()

    if not access_token or not blog_name:
        return "오류: 티스토리 설정이 없습니다. set_tistory_config로 먼저 설정해주세요."

    html_content = markdown2.markdown(
        content,
        extras=["fenced-code-blocks", "tables", "strike", "header-ids"],
    )

    params = {
        "access_token": access_token,
        "output": "json",
        "blogName": blog_name,
        "title": title,
        "content": html_content,
        "visibility": str(visibility),
        "tag": tags,
    }
    if category_id:
        params["category"] = category_id

    data = urllib.parse.urlencode(params).encode("utf-8")
    req = urllib.request.Request(
        "https://www.tistory.com/apis/post/write",
        data=data,
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            result = json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        return f"발행 실패: {e}"

    tistory_resp = result.get("tistory", {})
    if tistory_resp.get("status") != "200":
        return f"발행 실패 (status={tistory_resp.get('status')}): {tistory_resp}"

    post_url = tistory_resp.get("url", "")
    visibility_label = "비공개" if visibility == 0 else "공개"
    return f"발행 완료 ({visibility_label}): {post_url}"


def main():
    mcp.run()


if __name__ == "__main__":
    main()
