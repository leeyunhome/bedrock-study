"""2-3 책 예제(bedrock-book/chapter2/2-3.py)를 현재 기준으로 옮긴 버전.

책과 다른 점
- BedrockLLM(텍스트 완성형) + anthropic.claude-v2:1 -> ChatBedrockConverse(대화형) + Nova Micro
  claude-v2 계열은 Bedrock에서 종료되었고, LangChain도 채팅 모델은 Converse 기반 클래스를 권장한다.
"""

from pathlib import Path
import sys

from langchain_aws import ChatBedrockConverse

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from common.config import CHAT_MODEL_ID, REGION


def main() -> None:
    llm = ChatBedrockConverse(
        model=CHAT_MODEL_ID, region_name=REGION, max_tokens=300, temperature=0.3
    )
    response = llm.invoke("랭체인으로 LLM 활용하기 참 쉽죠?")

    print(f"모델: {CHAT_MODEL_ID}")
    print(f"응답: {response.content}")
    print(f"토큰: {response.usage_metadata}")


if __name__ == "__main__":
    main()
