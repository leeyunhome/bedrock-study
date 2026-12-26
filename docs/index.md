---
title: Amazon Bedrock 학습 기록
---

『Amazon Bedrock으로 시작하는 실전 생성형 AI 개발』(2024년 12월 기준)을 2026년 콘솔과 SDK로 따라 하며 남기는 실습 기록입니다. 책과 바뀐 부분을 찾아 고치고, 결과는 화면이 아니라 모델 호출 로그와 토큰 수로 확인합니다.

원칙
- 전체 실습을 1만 원 안에서 끝낸다. 가장 싼 모델(Voxtral Mini 3B, Nova Micro)을 먼저 쓰고, 비용은 `tools/bedrock_cost.py`로 수시로 확인한다.
- 비교 실험은 한 번에 하나의 조건만 바꾸고, 대화를 지운 상태에서 한다.
- 모델이 형식을 지켰는지와 내용이 맞는지는 따로 판정한다.

## 실습 기록

| 날짜 | 책 | 내용 |
|---|---|---|
| 2026-12-12 | 2-2, 48~51쪽 | [콘솔 Workbench로 온도·시스템 프롬프트·최대 길이·정지 시퀀스·토큰·비교 모드·파일 올리기 실습](labs/2026-12-12-console-playground.md) |
| 2026-12-13 | 2-2, 53~60쪽 | [boto3 invoke_model·LangChain·Converse API 비교 및 문서·이미지 블록 실습](labs/2026-12-13-api-comparison.md) |
| 2026-12-13 | 3-3, 68~73쪽 | [XML 태그 구조화 프롬프트와 시스템 프롬프트 유출 테스트](labs/2026-12-13-claude-prompting.md) |
| 2026-12-13 | 3-4, 74~90쪽 | [요약·3단계 번역·코드 생성 프롬프트 템플릿 실습](labs/2026-12-13-prompt-templates.md) |
| 2026-12-25 | 4-3, 96~104쪽 | [LangChain RAG: RAG 유무·답변 모델·질문 비교](labs/2026-12-25-langchain-rag.md) |
| 2026-12-26 | 4-4, 105-110·123-126쪽 | [관리형 지식 기반 RAG: S3 Vectors 구성·콘솔 테스트·API 호출과 지시문 비교, 메타데이터 필터링](labs/2026-12-26-knowledge-bases.md) |

## 도구

| 파일 | 하는 일 |
|---|---|
| `tools/bedrock_cost.py` | CloudWatch 토큰 지표에 모델 단가를 곱해 리전·모델별 사용액 추정 |
| `tools/enable_invocation_logging.py` | 모델 호출 로깅을 S3로 켜고 7일 뒤 자동 삭제 |
| `tools/read_invocation_logs.py` | S3 호출 로그를 읽어 프롬프트·설정·토큰·stopReason 요약 |
