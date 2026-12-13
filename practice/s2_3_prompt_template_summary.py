"""3-4 프롬프트 템플릿 예시: 요약(책 74~76쪽 응용).

<text>, <instructions> XML 태그와 <thinking>/<summary> 출력 분리를 적용한
추상적 요약 템플릿을 Nova Micro로 실행한다.
"""

from pathlib import Path
import re
import sys

import boto3

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from common.config import NOVA_MICRO_MODEL_ID, REGION

SOURCE_TEXT = (
    "내쉬 균형은 수학자 존 내쉬의 이름을 따서 명명되었습니다. "
    "게임이론에서 내쉬 균형이란 두 명이나 그 이상의 경기자들의 비협조적인 게임에서 "
    "각 경기자들이 다른 경기자들의 균형전략을 알고 있다고 가정할 때 "
    "어떠한 경기자들도 자신의 전략을 바꾸지 않게 되는 해결 방식입니다. "
    "만약 각 경기자들이 자신의 전략을 고수하고 아무도 전략을 바꾸지 않는다면 "
    "현재의 전략선택은 내쉬 균형에 부합하는 결과를 갖게 됩니다. "
    "내쉬 균형의 개념은 1838년 쿠르노의 과점이론에서 처음 사용되어 알려졌습니다."
)

PROMPT_TEMPLATE = """다음 주어진 텍스트를 읽어 주세요.

<text>
{text}
</text>

<instructions>
1. 텍스트의 핵심 내용을 파악하세요.
2. 불필요한 세부사항은 제외하고 중요한 개념만 포함하세요.
3. 원문의 의미를 왜곡하지 않도록 주의하세요.
4. 한 문장으로 간결하게 요약하세요.
5. 서문이나 설명 없이 바로 작업의 결과를 출력하세요.
6. 존댓말로 출력해 주세요.
</instructions>

먼저 <thinking> 태그에 요약 사고 과정을 3줄 이내로 정리하고, 마지막에 <summary> 태그 안에 한 문장 요약만 출력하세요."""


def extract_tag(text: str, tag: str) -> str | None:
    """지정한 XML 태그 내부 문자열을 추출한다."""
    match = re.search(rf"<{tag}>(.*?)</{tag}>", text, re.DOTALL)
    return match.group(1).strip() if match else None


def main() -> None:
    client = boto3.client("bedrock-runtime", region_name=REGION)
    prompt = PROMPT_TEMPLATE.format(text=SOURCE_TEXT)

    response = client.converse(
        modelId=NOVA_MICRO_MODEL_ID,
        messages=[{"role": "user", "content": [{"text": prompt}]}],
        inferenceConfig={"maxTokens": 400, "temperature": 0.2},
    )

    usage = response["usage"]
    raw_text = response["output"]["message"]["content"][0]["text"]
    thinking = extract_tag(raw_text, "thinking")
    summary = extract_tag(raw_text, "summary")

    print(f"모델: {NOVA_MICRO_MODEL_ID}")
    print(f"멈춘 이유: {response['stopReason']}")
    print(f"토큰 - 입력: {usage['inputTokens']}, 출력: {usage['outputTokens']}")
    print(f"태그 파싱 - thinking: {thinking is not None}, summary: {summary is not None}")
    if summary is not None:
        print(f"\n[사고 과정]\n{thinking}\n\n[요약]\n{summary}")
    else:
        print(f"\n[원본 응답]\n{raw_text}")


if __name__ == "__main__":
    main()
