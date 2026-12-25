"""3-4 프롬프트 템플릿 예시: 3단계 번역 에이전트(책 77~80쪽 응용).

1) 초기 번역 -> 2) 전문가 검토 -> 3) 번역 수정 순서로
체이닝(Prompt Chaining)하여 번역 품질 변화를 확인한다.
"""

from pathlib import Path
import sys

import boto3

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from common.config import CLAUDE_HAIKU_MODEL_ID, NOVA_MICRO_MODEL_ID, REGION

SOURCE_TEXT = (
    "You can't connect the dots looking forward; you can only connect them looking backwards. "
    "So you have to trust that the dots will somehow connect in your future. "
    "This approach has never let me down, and it has made all the difference in my life."
)

STEP1_PROMPT = """다음은 영어에서 한국어로의 번역 작업입니다. 주어진 텍스트를 한국어로 번역해 주세요.
번역 외의 다른 설명이나 텍스트는 제공하지 마세요.

<SOURCE_TEXT>
{source_text}
</SOURCE_TEXT>"""

STEP2_PROMPT = """당신은 영어에서 한국어로의 번역을 전문으로 하는 언어학자입니다.
원문과 초기 번역을 읽고, 정확성·유창성·스타일·용어 측면에서 개선할 점을 3가지 이내로 제안하세요.
제안 목록만 출력하고 다른 내용은 포함하지 마세요.

<SOURCE_TEXT>
{source_text}
</SOURCE_TEXT>

<TRANSLATION>
{translation}
</TRANSLATION>"""

STEP3_PROMPT = """당신은 영어에서 한국어로의 번역 편집을 전문으로 하는 언어학자입니다.
원문, 초기 번역, 전문가 제안을 바탕으로 번역을 다듬어 주세요.
수정된 번역만 출력하고 다른 내용은 포함하지 마세요.

<SOURCE_TEXT>
{source_text}
</SOURCE_TEXT>

<TRANSLATION>
{translation}
</TRANSLATION>

<EXPERT_SUGGESTIONS>
{suggestions}
</EXPERT_SUGGESTIONS>"""


def ask(client, prompt: str, model_id: str = NOVA_MICRO_MODEL_ID) -> tuple[str, dict]:
    """단일 프롬프트를 지정한 모델로 호출하고 응답 텍스트와 토큰 정보를 반환한다."""
    response = client.converse(
        modelId=model_id,
        messages=[{"role": "user", "content": [{"text": prompt}]}],
        inferenceConfig={"maxTokens": 400, "temperature": 0.2},
    )
    text = response["output"]["message"]["content"][0]["text"].strip()
    return text, response["usage"]


def main() -> None:
    client = boto3.client("bedrock-runtime", region_name=REGION)

    step1, u1 = ask(
        client, STEP1_PROMPT.format(source_text=SOURCE_TEXT), NOVA_MICRO_MODEL_ID
    )
    step2, u2 = ask(
        client,
        STEP2_PROMPT.format(source_text=SOURCE_TEXT, translation=step1),
        CLAUDE_HAIKU_MODEL_ID,
    )
    step3, u3 = ask(
        client,
        STEP3_PROMPT.format(
            source_text=SOURCE_TEXT, translation=step1, suggestions=step2
        ),
        CLAUDE_HAIKU_MODEL_ID,
    )

    print(f"1단계 모델: {NOVA_MICRO_MODEL_ID}")
    print(f"2·3단계 모델: {CLAUDE_HAIKU_MODEL_ID}")
    print(f"[1단계 초기 번역] ({u1['inputTokens']}/{u1['outputTokens']}토큰)\n{step1}\n")
    print(f"[2단계 전문가 검토] ({u2['inputTokens']}/{u2['outputTokens']}토큰)\n{step2}\n")
    print(f"[3단계 수정 번역] ({u3['inputTokens']}/{u3['outputTokens']}토큰)\n{step3}")


if __name__ == "__main__":
    main()
