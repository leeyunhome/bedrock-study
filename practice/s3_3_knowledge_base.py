"""4-4 Bedrock 지식 기반을 API로 호출(책 125~126쪽 코드 4-8, 4-9 응용).

책과 다른 점
1. 벡터 저장소가 OpenSearch Serverless/Aurora가 아니라 S3 Vectors인 지식 기반을 호출한다.
2. 지식 기반 ID를 코드에 적지 않고 이름으로 찾는다.
3. 답변 모델은 Nova Micro(추론 프로파일), maxTokens=300, temperature=0.2로 4-3절과 맞춘다.

모드
- retrieve: 질문과 가까운 청크만 찾는다. 답은 만들지 않는다.
- rag: retrieve_and_generate로 검색과 답변 생성을 한 번에 한다.
  --korean 을 주면 기본 지시문 대신 한국어로 답하라는 지시문(promptTemplate)을 쓴다.

--doc-type 을 주면 꼬리표(.metadata.json)의 doc_type이 같은 문서에서만 찾는다(책 123~124쪽).
"""

from pathlib import Path
import argparse
import sys

import boto3

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from common.config import NOVA_MICRO_MODEL_ID, REGION

KB_NAME = "bedrock-study-kb-s3vectors"
QUESTION = "Titan Embedding V2가 지원하는 차원을 모두 알려 줘."

# $search_results$ 자리에 찾은 청크가, $output_format_instructions$ 자리에 출처 표시 지시가 들어간다.
KOREAN_TEMPLATE = """검색 결과에 있는 정보만 사용해 질문에 간결하게 답하세요.
검색 결과에 답이 없으면 지어내지 말고 모른다고 말하세요.
반드시 한국어로 답하세요.

$search_results$

$output_format_instructions$"""


def find_kb_id(name: str) -> str:
    """지식 기반 이름으로 ID를 찾는다."""
    client = boto3.client("bedrock-agent", region_name=REGION)
    for page in client.get_paginator("list_knowledge_bases").paginate():
        for kb in page["knowledgeBaseSummaries"]:
            if kb["name"] == name:
                return kb["knowledgeBaseId"]
    sys.exit(f"지식 기반을 찾지 못했습니다: {name} ({REGION})")


def search_config(top_k: int, doc_type: str | None) -> dict:
    """찾을 청크 수와 메타데이터 필터를 검색 설정으로 만든다."""
    vector = {"numberOfResults": top_k}
    if doc_type:
        vector["filter"] = {"equals": {"key": "doc_type", "value": doc_type}}
    return {"vectorSearchConfiguration": vector}


def run_retrieve(runtime, kb_id: str, question: str, top_k: int, doc_type: str | None) -> None:
    response = runtime.retrieve(
        knowledgeBaseId=kb_id,
        retrievalQuery={"text": question},
        retrievalConfiguration=search_config(top_k, doc_type),
    )
    for i, result in enumerate(response["retrievalResults"], 1):
        text = " ".join(result["content"]["text"].split())
        source = result["location"]["s3Location"]["uri"].rsplit("/", 1)[-1]
        tag = result.get("metadata", {}).get("doc_type", "꼬리표 없음")
        print(f"[{i}] 점수 {result['score']:.4f} | {source} ({tag}) | {len(text)}자 | {text[:60]}...")


def run_rag(
    runtime, kb_id: str, question: str, top_k: int, korean: bool, doc_type: str | None
) -> None:
    generation = {
        "inferenceConfig": {"textInferenceConfig": {"maxTokens": 300, "temperature": 0.2}}
    }
    if korean:
        generation["promptTemplate"] = {"textPromptTemplate": KOREAN_TEMPLATE}

    response = runtime.retrieve_and_generate(
        input={"text": question},
        retrieveAndGenerateConfiguration={
            "type": "KNOWLEDGE_BASE",
            "knowledgeBaseConfiguration": {
                "knowledgeBaseId": kb_id,
                "modelArn": NOVA_MICRO_MODEL_ID,
                "retrievalConfiguration": search_config(top_k, doc_type),
                "generationConfiguration": generation,
            },
        },
    )
    print(f"응답:\n{response['output']['text']}\n")
    print("출처:")
    for i, citation in enumerate(response["citations"], 1):
        part = citation["generatedResponsePart"]["textResponsePart"]["text"]
        print(f"({i}) 답의 부분: {part}")
        for ref in citation["retrievedReferences"]:
            text = " ".join(ref["content"]["text"].split())
            print(f"    근거 청크: {text[:80]}...")


def main() -> None:
    parser = argparse.ArgumentParser(description="Bedrock 지식 기반 API 실습")
    parser.add_argument("--mode", choices=["retrieve", "rag"], default="retrieve")
    parser.add_argument("--question", default=QUESTION)
    parser.add_argument("--top-k", type=int, default=5)
    parser.add_argument("--korean", action="store_true", help="rag 모드에서 한국어 지시문 사용")
    parser.add_argument("--doc-type", help="이 doc_type 꼬리표가 붙은 문서에서만 검색")
    args = parser.parse_args()
    if args.korean and args.mode != "rag":
        parser.error("--korean은 --mode rag에서만 쓸 수 있습니다.")

    kb_id = find_kb_id(KB_NAME)
    runtime = boto3.client("bedrock-agent-runtime", region_name=REGION)
    print(f"모드: {args.mode} | 필터: {args.doc_type or '없음'} | 질문: {args.question}\n")
    if args.mode == "retrieve":
        run_retrieve(runtime, kb_id, args.question, args.top_k, args.doc_type)
    else:
        run_rag(runtime, kb_id, args.question, args.top_k, args.korean, args.doc_type)


if __name__ == "__main__":
    main()
