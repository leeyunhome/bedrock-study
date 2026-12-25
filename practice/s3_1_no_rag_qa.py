"""4-3 LangChain으로 RAG 구현: RAG 적용 전 기준선 확인(책 98쪽 코드 4-1 응용).

참고 문서(RAG) 없이 LLM에만 질문했을 때 최신·세부 스펙 질문에서
모른다고 답하거나 할루시네이션(틀린 차원 수)이 나오는지 먼저 확인한다.
"""

from pathlib import Path
import sys

from langchain_aws import ChatBedrockConverse

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from common.config import CHAT_MODEL_ID, REGION

QUESTION = "Titan Embedding V2는 몇 차원인가요?"


def main() -> None:
    llm = ChatBedrockConverse(
        model=CHAT_MODEL_ID,
        region_name=REGION,
        max_tokens=300,
        temperature=0.2,
    )
    response = llm.invoke(QUESTION)

    print(f"모델: {CHAT_MODEL_ID}")
    print(f"질문: {QUESTION}")
    print(f"토큰: {response.usage_metadata}")
    print(f"응답:\n{response.content}")


if __name__ == "__main__":
    main()
