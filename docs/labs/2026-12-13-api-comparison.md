---
title: "2-2 코드 실습: invoke_model, LangChain, Converse API 비교"
---

- 날짜: 2026-12-12 ~ 12-13 (KST)
- 책: 『Amazon Bedrock으로 시작하는 실전 생성형 AI 개발』 2장 2-2절, 53~60쪽(boto3 `invoke_model`, LangChain, `converse` API)
- 환경: `us-west-2`, Python(`.venv`), `boto3`, `langchain-aws` 1.10.0
- 모델: Claude Haiku 4.5(`us.anthropic.claude-haiku-4-5-20251001-v1:0`), Amazon Nova Micro(`us.amazon.nova-micro-v1:0`), Amazon Nova Lite(`us.amazon.nova-lite-v1:0`)

## 책과 지금 코드의 차이

책은 2024년 12월 기준이라 종료된 모델과 구형 LangChain 클래스를 현재 기준으로 바꿨다.

| 책 (2024-12) | 지금 (2026-12) | 실습 파일 |
|---|---|---|
| `invoke_model` + `claude-3-haiku` | `invoke_model` + Claude Haiku 4.5 | `practice/s1_2_invoke_model.py` |
| `BedrockLLM` + `claude-v2:1` | `ChatBedrockConverse` + Nova Micro | `practice/s1_3_langchain.py` |
| 모델별 API 직접 호출 | `client.converse`로 두 모델 비교 | `practice/s1_compare_models.py` |
| 콘솔 파일 첨부 대체(응용) | Converse `document` 블록 CSV 첨부 + Nova Lite | `practice/s1_4_converse_document.py` |
| Converse 이미지 분석(2-4.py) | Converse `image` 블록 PNG 차트 분석 + Nova Lite | `practice/s1_5_converse_image.py` |

## 실습 1. invoke_model과 공급자 고유 요청 형식 (53쪽)

`practice/s1_2_invoke_model.py`에 `max_tokens=300`, `temperature=0.5`, 프롬프트 `"이 책을 읽고 있는 독자에게, 응원의 말을 한문장으로 적어줘"`를 넣고 실행했다.

| 실험 | 결과 | 토큰 (입력/출력) | 판정 |
|---|---|---|---|
| Claude Haiku 4.5 (12-12 21:07 KST) | `stop_reason: end_turn`, `# 응원의 말` 제목 + 1문장 | 43 / 49 | 내용 맞음, 제목이 붙어 형식은 살짝 벗어남 |
| `modelId`만 Nova Micro로 교체 (12-12 21:25 KST) | `ValidationException: extraneous key [max_tokens] is not permitted` | 미과금 (0원) | 요청 거부(S3 로그에도 `errorCode: ValidationException` 기록) |
| Claude Haiku 4.5 원복 재실행 (12-12 21:36 KST) | `stop_reason: end_turn`, `# 응원의 말` 제목 + 1문장 | 43 / 66 | 정상 응답 확인 |

배운 점
- `invoke_model`은 공급자 고유 JSON 형식을 그대로 보내므로 모델을 바꾸면 요청 본문(`anthropic_version`, `max_tokens` 등)과 응답 파싱을 모두 고쳐야 한다.
- `tools/read_invocation_logs.py`는 Converse 응답 스키마 기준이라 `invoke_model` 로그는 원본 JSON 필드(`stop_reason`, `content`)로 확인했다.

## 실습 2. LangChain ChatBedrockConverse와 max_tokens 절단 (54~55쪽)

`practice/s1_3_langchain.py`는 Nova Micro에 `max_tokens=300`, `temperature=0.3`으로 `"랭체인으로 LLM 활용하기 참 쉽죠?"`(길이 지시 없음)를 보낸다.

| 실행 시각 (KST) | 설정 변환 (S3 로그) | 토큰 (입력/출력) | 멈춘 이유 |
|---|---|---|---|
| 12-12 21:55 | `{'maxTokens': 300, 'temperature': 0.3}` | 28 / 300 | `max_tokens` (문장 중간 절단) |
| 12-13 16:16 | `{'maxTokens': 300, 'temperature': 0.3}` | 28 / 300 | `max_tokens` (`"다른"`에서 절단) |

내용 정확성 판정
- 틀림. Nova Micro가 LangChain을 "Language Chain, 여러 언어 모델을 연결하는 방법"으로 부정확하게 설명했다(실제는 LLM과 프롬프트·도구·검색기 등을 연결해 앱을 만드는 프레임워크).

배운 점
- `ChatBedrockConverse`는 내부적으로 Converse API를 호출해 `max_tokens`를 `maxTokens`로 자동 변환하므로, `invoke_model`과 달리 Nova Micro에서도 오류 없이 동작했다.
- 프롬프트 길이 지시 없이 `max_tokens`만 두면 문장 중간에서 잘린다(콘솔 실습 3과 동일).

## 실습 3. boto3 converse API로 두 모델 직접 비교 (58~59쪽)

`practice/s1_compare_models.py`에서 질문 `"RAG(검색 증강 생성)가 무엇인지 초보자에게 세 문장으로 설명해 줘."`, `maxTokens: 300`, `temperature: 0.3`을 같은 요청 형식으로 두 모델에 보냈다(12-13 16:23 KST).

| 모델 | 토큰 (입력/출력) | 멈춘 이유 | 형식 판정 | 내용 판정 |
|---|---|---|---|---|
| Nova Micro | 49 / 225 | `end_turn` | 맞음 (정확히 3문장) | 부분적으로 틀림 (검색→생성 흐름을 흐리게 설명) |
| Claude Haiku 4.5 | 47 / 233 | `end_turn` | 살짝 벗어남 (`# RAG(검색 증강 생성) 간단 설명` 제목 추가) | 맞음 (외부 자료 검색 기반 답변·교과서 비유·환각 감소) |

배운 점
- LangChain 없이 순수 `boto3`의 `client.converse(...)`만 써도 Bedrock Converse API가 모델별 형식을 통일해 `modelId`만 바꿔 호출할 수 있다.
- "세 문장으로" 길이 지시 덕분에 두 모델 모두 `end_turn`으로 완결됐고, 같은 한국어 질문에서도 입력 토큰(49 vs 47)과 설명 정확도가 달랐다.

## 실습 4. Converse API 문서 블록으로 CSV 파일 첨부 (59~60쪽)

`practice/s1_4_converse_document.py`에서 모델 `Nova Lite`, `maxTokens: 300`, `temperature: 0.2` 설정으로 `practice/files/bedrock_prices_us-east-1.csv`(`format: csv`, `name: bedrock-prices`, `source.bytes`)를 `document` `ContentBlock`에 담아 `"첨부한 표만 보고 답해 줘. 출력 단가가 가장 싼 모델과 그 단가를 한 문장으로 말해 줘."`라고 질의했다(12-13 17:17 KST).

| 방식 | 토큰 (입력/출력) | 멈춘 이유 | 결과 및 판정 |
|---|---|---|---|
| 콘솔 실습 7 (텍스트 붙여 넣기, 해당 질문 턴) | 759 (1턴 기준 261) / 261 | `end_turn` | `Voxtral Mini 3B`, 0.04달러 맞음 |
| 코드 실습 4 (`document` 블록 `bytes` 첨부) | 290 / 49 | `end_turn` | `"출력 단가가 가장 싼 모델은 Mistral AI의 Voxtral Mini 3B이며, 그 단가는 0.04 USD입니다."` (65자), 형식·내용 모두 맞음 |

배운 점
- 콘솔 Workbench에 없던 파일 첨부도 Converse API의 `document` `ContentBlock`으로 처리할 수 있고, 입력 토큰은 텍스트 붙여 넣기와 비슷하다(290 vs 261).
- "한 문장으로" 지시 덕분에 출력이 49토큰으로 크게 줄었다.

## 실습 5. Converse API 이미지 블록으로 그래프 PNG 분석 (58~60쪽)

`practice/s1_5_converse_image.py`에서 모델 `Nova Lite`, `maxTokens: 300`, `temperature: 0.2` 설정으로 그래프 이미지 `docs/labs/images/2026-12-12-token-ko-en-slope.png`를 `image` `ContentBlock`에 담아 `"서문 없이 이 그래프 이미지를 분석해 줘. 두 모델의 한국어·영어 수치를 각각 적고, 핵심 차이를 한 문장으로 요약해 줘."`라고 질의했다(12-13 17:32 KST).

| 방식 | 토큰 (입력/출력) | 멈춘 이유 | 결과 및 판정 |
|---|---|---|---|
| CSV `document` 블록 (`s1_4_converse_document.py`) | 290 / 49 | `end_turn` | 내용 맞음 (`Voxtral Mini 3B`, 0.04 USD) |
| PNG `image` 블록 (`s1_5_converse_image.py`) | 2,353 / 196 | `end_turn` | 내용 틀림 (`"Nova Micro 38"`을 모델명으로 착각해 한국어 21점·영어 12점, Voxtral을 한국어 15점·영어 15점으로 밀려 읽음) |

배운 점
- 이미지 호출의 입력은 2,353토큰으로 CSV 호출(290토큰)의 8배가 넘었고, 숫자도 잘못 읽었다.
- 다만 두 호출은 자료(단가표 CSV와 토큰 수 그래프)와 질문이 서로 달라 형식만의 차이로 볼 수 없다. 표를 이미지로 보내는 것이 더 비싸고 부정확한지 확인하려면 같은 표를 CSV와 이미지로 각각 보내 같은 질문을 해야 한다.

## 한눈에 보는 토큰·종료 사유 비교

![코드 실습 6회 호출의 입력 vs 출력 토큰 산점도](images/2026-12-13-api-tokens-scatter.png)

시각화 해석 (산점도, 반병현 강의 007): 길이 지시가 없던 LangChain 2회 호출만 출력 300토큰 상한(`max_tokens`)에 걸렸고 나머지 4회는 모두 `end_turn`으로 완결됐다. 따라서 `max_tokens`는 비용 상한으로, 프롬프트 길이 지시는 완결성 제어로 함께 써야 한다(숨기는 것: `(28, 300)` 위치의 LangChain 2회 호출은 좌표가 완전히 같아 점 하나로 겹쳐 보인다).

## 남은 것

- 3장 프롬프트 엔지니어링(63쪽~): 3-1~3-4절 실습.
