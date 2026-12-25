"""3-4 프롬프트 템플릿 예시: 코드 생성(책 84~90쪽 응용).

<task>, <documents>, <instructions>, <output_format> XML 태그로
HTML/CSS 코드 생성을 지시하고 <htmlcode>/<csscode> 분리와 제약 준수를 검증한다.
"""

from pathlib import Path
import re
import sys

import boto3

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from common.config import CLAUDE_HAIKU_MODEL_ID, REGION

BASE_HTML = """<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8">
  <title>GreenCare</title>
</head>
<body>
  <header><h1>GreenCare</h1></header>
  <main></main>
</body>
</html>"""

BASE_CSS = """body { font-family: sans-serif; margin: 0; padding: 16px; }
header { border-bottom: 1px solid #ddd; }"""

PROMPT_TEMPLATE = """수행하려는 프로그래밍 작업은 다음과 같습니다.
<task>
기존 HTML의 <main> 안에 대표 스킨케어 상품 2개를 보여 주는 반응형 상품 카드 섹션을 추가하세요.
</task>

<documents>
  <document index="1">
    <source>HTML code</source>
    <document_content>
{html_code}
    </document_content>
  </document>
  <document index="2">
    <source>CSS code</source>
    <document_content>
{css_code}
    </document_content>
  </document>
</documents>

<instructions>
1. 시맨틱 HTML과 반응형 CSS(grid 또는 flex)를 사용하세요.
2. HTML <head> 안에 <link rel="stylesheet" href="styles.css">를 추가하세요.
3. 모든 <img> 태그에 src와 alt 속성을 넣고, src는 반드시 'images/'로 시작하세요.
4. 전체 코드는 간결하게 유지해 출력이 중간에 끊기지 않게 하세요.
</instructions>

<output_format>
1. HTML 코드는 <htmlcode></htmlcode> 태그 안에 작성하세요.
2. CSS 코드는 <csscode></csscode> 태그 안에 작성하세요.
3. 서문이나 설명 없이 태그 결과만 출력하세요.
</output_format>"""


def extract_tag(text: str, tag: str) -> str | None:
    """지정한 XML 태그 내부 문자열을 추출한다."""
    match = re.search(rf"<{tag}>(.*?)</{tag}>", text, re.DOTALL)
    return match.group(1).strip() if match else None


def main() -> None:
    client = boto3.client("bedrock-runtime", region_name=REGION)
    prompt = PROMPT_TEMPLATE.format(html_code=BASE_HTML, css_code=BASE_CSS)

    response = client.converse(
        modelId=CLAUDE_HAIKU_MODEL_ID,
        messages=[{"role": "user", "content": [{"text": prompt}]}],
        inferenceConfig={"maxTokens": 1200, "temperature": 0.2},
    )

    usage = response["usage"]
    raw_text = response["output"]["message"]["content"][0]["text"]
    html = extract_tag(raw_text, "htmlcode")
    css = extract_tag(raw_text, "csscode")

    print(f"모델: {CLAUDE_HAIKU_MODEL_ID}")
    print(f"멈춘 이유: {response['stopReason']}")
    print(f"토큰 - 입력: {usage['inputTokens']}, 출력: {usage['outputTokens']}")
    print(f"태그 파싱 - htmlcode: {html is not None}, csscode: {css is not None}")

    if html is not None:
        has_css_link = "styles.css" in html
        has_images_src = "images/" in html
        has_alt = "alt=" in html
        print(
            f"제약 검증 - styles.css: {has_css_link}, "
            f"images/: {has_images_src}, alt=: {has_alt}"
        )
        print("\n[HTML 미리보기 (앞 12줄)]")
        print("\n".join(html.splitlines()[:12]))
    if css is not None:
        print("\n[CSS 미리보기 (앞 8줄)]")
        print("\n".join(css.splitlines()[:8]))


if __name__ == "__main__":
    main()
