"""3-3 구조화된 프롬프트 실습(책 70~72쪽 응용).

XML 태그(<thinking>, <answer>)로 모델의 추론 과정과 최종 답변을 분리하고 정규식으로 파싱한다.
"""

from pathlib import Path
import re
import sys

import boto3

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from common.config import CLAUDE_HAIKU_MODEL_ID, REGION

PROMPT = (
    "Amazon Bedrock에 관련된 AI 도서의 목차 계획을 5단원 이내로 작성해 주세요.\n\n"
    "목차 계획을 작성하기 전에 <thinking> 태그 안에 책의 개요·목표 독자층·설명 난이도를 "
    "총 3줄 이내로 짧게 정리하세요. 마지막으로 <answer> 태그 안에 5단원 이내의 목차를 "
    "단원 제목과 핵심 내용 1줄씩만 간결하게 작성하세요."
)


def extract_tag(text: str, tag: str) -> str | None:
    """지정한 XML 태그 내부 문자열을 추출한다. 태그가 없으면 None을 반환한다."""
    match = re.search(rf"<{tag}>(.*?)</{tag}>", text, re.DOTALL)
    return match.group(1).strip() if match else None


def main() -> None:
    client = boto3.client("bedrock-runtime", region_name=REGION)
    response = client.converse(
        modelId=CLAUDE_HAIKU_MODEL_ID,
        messages=[{"role": "user", "content": [{"text": PROMPT}]}],
        inferenceConfig={"maxTokens": 700, "temperature": 0.3},
    )

    usage = response["usage"]
    raw_text = response["output"]["message"]["content"][0]["text"]
    thinking = extract_tag(raw_text, "thinking")
    answer = extract_tag(raw_text, "answer")

    print(f"모델: {CLAUDE_HAIKU_MODEL_ID}")
    print(f"멈춘 이유: {response['stopReason']}")
    print(f"토큰 - 입력: {usage['inputTokens']}, 출력: {usage['outputTokens']}")
    print(
        f"태그 파싱 - thinking: {thinking is not None}, answer: {answer is not None}"
    )

    if thinking is not None and answer is not None:
        print("\n[추론 과정 (<thinking>)]\n" + thinking)
        print("\n[최종 답변 (<answer>)]\n" + answer)
    else:
        print("\n[원본 응답]\n" + raw_text)


if __name__ == "__main__":
    main()
