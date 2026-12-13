"""2-2 Converse API 이미지 분석 실습(책 58~60쪽 2-4.py 응용).

그래프 PNG 이미지를 image ContentBlock으로 보내 수치 추출과 요약을 확인한다.
"""

from pathlib import Path
import sys

import boto3

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from common.config import NOVA_LITE_MODEL_ID, REGION

IMAGE_PATH = (
    Path(__file__).resolve().parent.parent
    / "docs"
    / "labs"
    / "images"
    / "2026-12-12-token-ko-en-slope.png"
)
PROMPT = (
    "서문 없이 이 그래프 이미지를 분석해 줘. "
    "두 모델의 한국어·영어 수치를 각각 적고, 핵심 차이를 한 문장으로 요약해 줘."
)


def main() -> None:
    client = boto3.client("bedrock-runtime", region_name=REGION)
    image_bytes = IMAGE_PATH.read_bytes()

    response = client.converse(
        modelId=NOVA_LITE_MODEL_ID,
        messages=[
            {
                "role": "user",
                "content": [
                    {"text": PROMPT},
                    {
                        "image": {
                            "format": "png",
                            "source": {"bytes": image_bytes},
                        }
                    },
                ],
            }
        ],
        inferenceConfig={"maxTokens": 300, "temperature": 0.2},
    )

    usage = response["usage"]
    text = response["output"]["message"]["content"][0]["text"]
    print(f"모델: {NOVA_LITE_MODEL_ID}")
    print(f"멈춘 이유: {response['stopReason']}")
    print(f"토큰 - 입력: {usage['inputTokens']}, 출력: {usage['outputTokens']}")
    print(f"응답:\n{text}")


if __name__ == "__main__":
    main()
