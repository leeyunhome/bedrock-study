"""S1 첫 번째 실습: Bedrock Converse API로 첫 질문 보내기."""

from pathlib import Path
import sys

import boto3

# 프로젝트 루트를 모듈 경로에 추가하여 어디서 실행해도 common.config를 찾도록 함
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from common.config import CHAT_MODEL_ID, REGION


def ask_bedrock(prompt: str, model_id: str = CHAT_MODEL_ID) -> None:
    """지정한 Bedrock 모델에 단일 질문을 보내고 응답과 토큰 사용량을 출력한다."""
    client = boto3.client("bedrock-runtime", region_name=REGION)
    response = client.converse(
        modelId=model_id,
        messages=[
            {
                "role": "user",
                "content": [{"text": prompt}],
            }
        ],
        inferenceConfig={"maxTokens": 300, "temperature": 0.3},
    )

    text = response["output"]["message"]["content"][0]["text"]
    usage = response["usage"]

    print(f"모델: {model_id}")
    print(f"응답:\n{text}\n")
    print(
        f"토큰 사용량 - 입력: {usage['inputTokens']}, "
        f"출력: {usage['outputTokens']}, 합계: {usage['totalTokens']}"
    )


if __name__ == "__main__":
    ask_bedrock("Amazon Bedrock의 Converse API가 무엇인지 한 문단으로 쉽게 설명해 줘.")
