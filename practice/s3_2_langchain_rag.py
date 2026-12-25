"""4-3 LangChain으로 RAG 구현(책 99~103쪽 코드 4-2 응용).

책과 다른 점
1. 문서 URL: 책의 https://aws.amazon.com/bedrock/titan/ 이 현재 /nova/ 로 리다이렉트되어
   Titan 차원 정보가 사라졌으므로, 공식 사용자 가이드(titan-embedding-models.html)를 로드한다.
2. 벡터 저장소: 상시 과금되는 RDS Aurora PostgreSQL(PGVector) 대신 추가 인프라 비용이 0원인
   LangChain Core의 InMemoryVectorStore를 사용해 동일한 LCEL RAG 파이프라인을 검증한다.
3. 모델 통제: s3_1_no_rag_qa.py와 비교하기 위해 동일한 Nova Micro(max_tokens=300, temperature=0.2)를 쓴다.
   --chat-model haiku 를 주면 답변 모델만 Claude Haiku 4.5로 바꾸고 나머지 조건은 그대로 둔다.
   --question 으로 질문만 바꿀 수 있다(질문이 바뀌면 검색 결과도 달라질 수 있다).
"""

from pathlib import Path
import argparse
import os
import sys

os.environ.setdefault("USER_AGENT", "bedrock-study-rag-lab/1.0")

from langchain_aws import BedrockEmbeddings, ChatBedrockConverse
from langchain_community.document_loaders import WebBaseLoader
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_text_splitters import RecursiveCharacterTextSplitter

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from common.config import CLAUDE_HAIKU_MODEL_ID, EMBED_MODEL_ID, NOVA_MICRO_MODEL_ID, REGION

CHAT_MODELS = {"nova": NOVA_MICRO_MODEL_ID, "haiku": CLAUDE_HAIKU_MODEL_ID}

DOC_URL = "https://docs.aws.amazon.com/bedrock/latest/userguide/titan-embedding-models.html"
QUESTION = "Titan Embedding V2는 몇 차원인가요?"

PROMPT_TEMPLATE = """마지막에 질문에 대한 간결한 답변을 제공하기 위해 다음 문맥을 활용하세요.
답을 모른다면 답을 지어내려고 하지 말고 모른다고 말하세요.

<context>
{context}
</context>

Question: {question}"""


def format_docs(docs) -> str:
    """검색된 문서 청크들을 하나의 문자열로 합친다."""
    return "\n\n".join(doc.page_content for doc in docs)


def main() -> None:
    parser = argparse.ArgumentParser(description="LangChain RAG 실습")
    parser.add_argument("--chat-model", choices=CHAT_MODELS, default="nova")
    parser.add_argument("--question", default=QUESTION)
    args = parser.parse_args()
    chat_model_id = CHAT_MODELS[args.chat_model]

    llm = ChatBedrockConverse(
        model=chat_model_id,
        region_name=REGION,
        max_tokens=300,
        temperature=0.2,
    )
    embeddings = BedrockEmbeddings(model_id=EMBED_MODEL_ID, region_name=REGION)

    loader = WebBaseLoader(DOC_URL)
    docs = loader.load()

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
    )
    splits = text_splitter.split_documents(docs)

    vectordb = InMemoryVectorStore.from_documents(
        documents=splits,
        embedding=embeddings,
    )
    retriever = vectordb.as_retriever()

    retrieved_count = 0

    def count_and_format(docs) -> str:
        nonlocal retrieved_count
        retrieved_count = len(docs)
        return format_docs(docs)

    prompt = PromptTemplate(
        template=PROMPT_TEMPLATE,
        input_variables=["context", "question"],
    )

    rag_chain = (
        {
            "context": retriever | count_and_format,
            "question": RunnablePassthrough(),
        }
        | prompt
        | llm
        | StrOutputParser()
    )

    answer = rag_chain.invoke(args.question)

    print(f"채팅 모델: {chat_model_id} | 임베딩 모델: {EMBED_MODEL_ID}")
    print(f"분할된 청크 수: {len(splits)} | 검색된 청크 수: {retrieved_count}")
    print(f"질문: {args.question}")
    print(f"응답:\n{answer}")


if __name__ == "__main__":
    main()
