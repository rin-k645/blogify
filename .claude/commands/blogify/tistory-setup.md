---
description: 티스토리 발행 설정 — Access Token 및 블로그 이름 저장
---

티스토리 발행 설정을 도와줄게. 아래 순서대로 진행해줘.

## 1단계 — 티스토리 앱 등록 및 Access Token 발급

아직 앱 등록을 안 했다면 아래 방법을 안내해줘.

**앱 등록:**
1. https://www.tistory.com/guide/api/manage/register 접속
2. 앱 이름, 설명, CallbackURL(임시로 `https://www.tistory.com/auth/kakao/redirect`) 입력 후 등록
3. 발급된 Client ID 복사

**Access Token 발급:**
1. 브라우저 주소창에 아래 URL을 입력 (CLIENT_ID를 발급받은 값으로 교체):
   ```
   https://www.tistory.com/oauth/authorize?client_id=CLIENT_ID&redirect_uri=https://www.tistory.com/auth/kakao/redirect&response_type=token
   ```
2. 티스토리 로그인 및 권한 허용
3. 리다이렉트된 URL에서 `access_token=` 뒤의 값 복사

> response_type=token (Implicit Grant) 방식은 코드 교환 없이 URL에서 바로 토큰을 받을 수 있어 CLI 환경에 적합하다.

---

## 2단계 — 설정 저장

사용자에게 다음 두 가지를 순서대로 물어봐줘:

1. "발급받은 Access Token을 입력해주세요."
2. "티스토리 블로그 이름을 입력해주세요. (예: myblog → myblog.tistory.com 이면 myblog 입력)"

두 값을 모두 받으면 `set_tistory_config` 툴을 호출해서 저장하고 결과를 알려줘.

$ARGUMENTS
