"""2-2 책 예제(bedrock-book/chapter2/2-2.py)를 현재 기준으로 옮긴 버전.

책과 다른 점
- 모델: anthropic.claude-3-haiku-20240307-v1:0 -> Claude Haiku 4.5 교차 리전 추론 프로필(us.)
- API는 책과 같이 invoke_model(모델 고유 요청 형식)을 쓴다. converse와 비교하려는 목적.
"""

from pathlib import Path
import json
import sys

import boto3

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from common.config import CLAUDE_HAIKU_MODEL_ID, REGION


def main() -> None:
    client = boto3.client("bedrock-runtime", region_name=REGION)
    prompt = "이 책을 읽고 있는 독자에게, 응원의 말을 한문장으로 적어줘"

    native_request = {
        "anthropic_version": "bedrock-2023-05-31",
        "max_tokens": 300,
        "temperature": 0.5,
        "messages": [
            {"role": "user", "content": [{"type": "text", "text": prompt}]},
        ],
    }

    response = client.invoke_model(
        modelId=CLAUDE_HAIKU_MODEL_ID, body=json.dumps(native_request)
    )
    body = json.loads(response["body"].read())

    print(f"모델: {CLAUDE_HAIKU_MODEL_ID}")
    print(f"응답: {body['content'][0]['text']}")
    usage = body.get("usage", {})
    print(f"토큰 - 입력: {usage.get('input_tokens')}, 출력: {usage.get('output_tokens')}")


if __name__ == "__main__":
    main()
