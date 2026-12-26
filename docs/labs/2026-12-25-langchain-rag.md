---
title: "4-3 LangChain으로 RAG 구현: RAG 유무, 답변 모델, 질문 비교"
---

- 날짜: 2026-12-25 (KST)
- 책: 『Amazon Bedrock으로 시작하는 실전 생성형 AI 개발』 4장 4-3절, 98-103쪽(코드 4-1, 4-2 응용)
- 환경: `us-west-2` Python(`.venv`), LangChain
- 답변 모델: Amazon Nova Micro, Claude Haiku 4.5 (`maxTokens=300`, `temperature=0.2`)
- 임베딩 모델: Amazon Titan Text Embeddings V2

## 책과 다른 점

- 문서: 책의 Titan 소개 페이지에서 차원 정보가 사라져 [공식 사용자 가이드](https://docs.aws.amazon.com/bedrock/latest/userguide/titan-embedding-models.html)를 불러왔다.
- 벡터 저장소: 상시 과금되는 Aurora PostgreSQL 대신 `InMemoryVectorStore`를 썼다. 따라서 책의 PGVector 연결은 실습하지 않았다.

## 실험: 같은 사실을 네 가지 조건으로 묻기

문서에 적힌 정답은 `1,024 (default), 512, 256`이다. 문서를 1,000자 단위(겹침 200자)로 나눈 청크 6개 중 4개를 검색해 문맥으로 넣었다.

| 실험 (시각 KST) | 조건 | 답 | 토큰 (입력/출력) | 멈춘 이유 | 내용 판정 |
|---|---|---|---|---|---|
| 1 (21:09) | RAG 없음, Nova Micro, 질문 A | 128차원 | 17 / 300 | `max_tokens` | 틀림(지어냄) |
| 2 (21:16) | RAG, Nova Micro, 질문 A | 1,024 | 886 / 41 | `end_turn` | 맞지만 512, 256이 빠짐 |
| 3 (21:23) | RAG, Claude Haiku 4.5, 질문 A | 1,024, 512, 256 | 960 / 79 | `end_turn` | 모두 맞음 |
| 4 (21:33) | RAG, Nova Micro, 질문 B | 1,024, 512, 256 | 895 / 48 | `end_turn` | 모두 맞음 |

- 질문 A: "Titan Embedding V2는 몇 차원인가요?"
- 질문 B: "Titan Embedding V2가 지원하는 차원을 모두 알려 줘."
- 호출 로그로 확인한 결과 실험 2, 3, 4에 들어간 문맥은 완전히 같았다. 2와 3은 답변 모델만, 2와 4는 질문만 다르다.
- 단가로 계산한 답변 호출 비용은 실험 3이 약 0.0014달러, 실험 4가 약 0.00004달러다.

배운 점
- 이 질문에서는 RAG를 붙인 실행이 지어낸 128차원 대신 문서의 값으로 답했다. 다만 실험 1과 2는 문맥뿐 아니라 지시문도 달랐다. RAG 쪽 프롬프트에만 "답을 모른다면 답을 지어내려고 하지 말고 모른다고 말하세요"라는 지시가 있어, 지어낸 답이 사라진 것이 문맥만의 효과인지는 가릴 수 없다. 문서의 값 1,024는 문맥에 들어 있던 것이다.
- 실험 2에서 빠진 값은 검색된 문맥 안에 있었다. 답이 부족할 때는 검색이 실패했는지, 찾은 내용을 답에 쓰지 않았는지를 로그로 먼저 나눠 봐야 한다.
- 이 경우에는 비싼 모델로 바꾸는 것과 필요한 범위를 질문에 적는 것 둘 다 통했고, 질문을 고치는 쪽이 훨씬 쌌다.

한계
- 조건마다 한 번씩만 실행했고 `temperature`가 0이 아니므로, 다시 실행하면 답이 달라질 수 있다.
- 청크가 6개뿐인 문서 하나로 시험해 검색 품질은 거의 검증하지 못했다.

실행 방법

```powershell
.venv\Scripts\python practice\s3_1_no_rag_qa.py
.venv\Scripts\python practice\s3_2_langchain_rag.py
.venv\Scripts\python practice\s3_2_langchain_rag.py --chat-model haiku
.venv\Scripts\python practice\s3_2_langchain_rag.py --question "Titan Embedding V2가 지원하는 차원을 모두 알려 줘."
```

## 남은 것

- 4-4절 관리형 Knowledge Bases(105-130쪽).
