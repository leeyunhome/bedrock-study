"""2-2 정리 실습: 같은 질문을 Nova Micro와 Claude Haiku 4.5에 보내 응답·토큰·지연 시간을 비교한다.

Converse API는 모델이 달라도 요청 형식이 같으므로 modelId만 바꿔 호출한다.
"""

from pathlib import Path
import sys
import time

import boto3

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from common.config import CLAUDE_HAIKU_MODEL_ID, NOVA_MICRO_MODEL_ID, REGION

PROMPT = "RAG(검색 증강 생성)가 무엇인지 초보자에게 세 문장으로 설명해 줘."
MODELS = [NOVA_MICRO_MODEL_ID, CLAUDE_HAIKU_MODEL_ID]


def main() -> None:
    client = boto3.client("bedrock-runtime", region_name=REGION)
    for model_id in MODELS:
        start = time.perf_counter()
        response = client.converse(
            modelId=model_id,
            messages=[{"role": "user", "content": [{"text": PROMPT}]}],
            inferenceConfig={"maxTokens": 300, "temperature": 0.3},
        )
        elapsed = time.perf_counter() - start
        usage = response["usage"]
        text = response["output"]["message"]["content"][0]["text"]

        print("=" * 70)
        print(f"모델: {model_id}")
        print(f"지연: {elapsed:.2f}초 (서버 측 {response['metrics']['latencyMs']}ms)")
        print(f"토큰 - 입력: {usage['inputTokens']}, 출력: {usage['outputTokens']}")
        print(f"응답:\n{text}")


if __name__ == "__main__":
    main()
