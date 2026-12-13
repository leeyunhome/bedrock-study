"""2-2 Converse API 파일 첨부 실습(책 58~60쪽 2-4.py 응용).

콘솔 Workbench에는 없던 파일 첨부 기능을 Converse API의 document ContentBlock으로 실행한다.
"""

from pathlib import Path
import sys

import boto3

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from common.config import NOVA_LITE_MODEL_ID, REGION

CSV_PATH = Path(__file__).resolve().parent / "files" / "bedrock_prices_us-east-1.csv"
PROMPT = "첨부한 표만 보고 답해 줘. 출력 단가가 가장 싼 모델과 그 단가를 한 문장으로 말해 줘."


def main() -> None:
    client = boto3.client("bedrock-runtime", region_name=REGION)
    csv_bytes = CSV_PATH.read_bytes()

    response = client.converse(
        modelId=NOVA_LITE_MODEL_ID,
        messages=[
            {
                "role": "user",
                "content": [
                    {"text": PROMPT},
                    {
                        "document": {
                            "format": "csv",
                            "name": "bedrock-prices",
                            "source": {"bytes": csv_bytes},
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
    print(f"응답: {text}")


if __name__ == "__main__":
    main()
