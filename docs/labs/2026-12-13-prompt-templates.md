---
title: "3-4 프롬프트 템플릿: 요약, 3단계 번역, 코드 생성"
---

- 날짜: 2026-12-13, 12-15, 12-17 (KST)
- 책: 『Amazon Bedrock으로 시작하는 실전 생성형 AI 개발』 3장 3-4절, 74-90쪽(요약·번역·코드 생성 템플릿)
- 환경: `us-west-2` Python(`.venv`) Converse API
- 모델: Amazon Nova Micro(`us.amazon.nova-micro-v1:0`), Claude Haiku 4.5(`us.anthropic.claude-haiku-4-5-20251001-v1:0`)

## 실습 1. 요약 프롬프트 템플릿 (74-76쪽)

`practice/s2_3_prompt_template_summary.py`에서 `<text>`와 `<instructions>`로 원문과 지침을 분리하고, `<thinking>`(3줄 이내)과 `<summary>`(한 문장 존댓말 요약) 태그를 Nova Micro로 추출했다(`maxTokens=400`, `temperature=0.2`).

| 항목 | 결과 |
|---|---|
| 토큰 (입력 / 출력) | 611 / 222 |
| 멈춘 이유 | `end_turn` |
| 태그 파싱 (`thinking` / `summary`) | `True` / `True` |
| 출력 요약 | `"내쉬 균형은 게임이론에서 각 경기자들이 다른 경기자들의 전략을 알고 있다고 가정할 때 어떠한 경기자도 전략을 바꾸지 않게 되는 해결 방식입니다."` |
| 판정 | 형식(한 문장·존댓말·XML 태그 닫힘)과 내용(내쉬 균형 핵심 정의) 모두 맞음 |

배운 점
- Claude 전용으로 소개된 XML 태그 구조화 템플릿(`74-76쪽`)이 Nova Micro에서도 그대로 안정적으로 동작했다.

## 실습 2. 3단계 번역 에이전트: Nova Micro 단독 vs Claude Haiku 4.5 검토 (77-80쪽)

`practice/s2_4_translation_reflection.py`에서 스티브 잡스 스탠퍼드 연설문 3문장을 1단계 초기 번역 → 2단계 전문가 검토 → 3단계 수정 번역 순서로 체이닝했다(`maxTokens=400`, `temperature=0.2`). 1차는 3단계 모두 Nova Micro로, 2차는 1단계만 Nova Micro로 두고 2·3단계를 Claude Haiku 4.5로 바꾸어 비교했다(12-15 21:37, 21:43 KST).

| 실험 | 단계별 토큰 (입력/출력) | 3단계 최종 번역 특징 | 판정 |
|---|---|---|---|
| 1차: 전 단계 Nova Micro | 1단계 138/185, 2단계 385/157, 3단계 539/155 (`end_turn`) | 불필요한 `<번역 텍스트>` 태그 제거, `"내 삶에 큰 변화를 가져왔습니다"`로 일부 개선됐으나 `"미래에서는 점들을 연결할 수 없습니다"` 오역과 `;` 직역·`"미래에서 점들을 연결될"` 비문은 남음 | 소형 모델 자기 검토 한계 |
| 2차: 1단계 Nova Micro + 2·3단계 Haiku 4.5 | 1단계 138/177, 3단계 773/154 (`end_turn`) | 2단계가 `유창성·용어·스타일 개선` 근거를 제시하고, 3단계에서 `;` 직역·`"그들을"`·부자연스러운 직역투가 모두 교정됨 | 품질 개선 확인 |

배운 점
- 1단계 초안은 단가가 싼 모델(`Nova Micro`)로 뽑고 2·3단계 검토·편집만 상위 모델(`Claude Haiku 4.5`)에 맡기는 하이브리드 체이닝이 비용과 품질 균형에 유리하다.
- 다만 인간 전문 번역가 번역("미래를 내다보면서 점들을 연결할 수는 없습니다...")과 비교하면, 공간 은유를 시간 의미로 풀고 연설문 어조를 살리려면 역할·문체 제약을 프롬프트에 더 구체적으로 주어야 한다.

## 실습 3. XML 구조화 코드 생성 템플릿과 제약 자동 검증 (84-90쪽)

`practice/s2_5_code_generation.py`에서 `<task>`, `<documents>`, `<instructions>`, `<output_format>` 태그로 기존 HTML/CSS에 반응형 상품 카드 2개를 추가하도록 Claude Haiku 4.5에 지시하고, `<htmlcode>`·`<csscode>` 태그 추출과 세 가지 HTML 제약(`styles.css`, `images/`, `alt=`) 준수를 자동 검사했다(`maxTokens=1200`, `temperature=0.2`, 12-17 03:48 KST).

| 항목 | 결과 |
|---|---|
| 토큰 (입력 / 출력) | 556 / 920 |
| 멈춘 이유 | `end_turn` |
| 태그 파싱 (`htmlcode` / `csscode`) | `True` / `True` (서문 없이 태그만 출력) |
| 제약 검증 (`styles.css` / `images/` / `alt=`) | `True` / `True` / `True` |
| 생성 코드 특징 | 시맨틱 `<section>`·`<article>` 구조, `images/product1.jpg`·`images/product2.jpg` 및 한국어 `alt` 설명, 반응형 CSS Grid(`repeat(auto-fit, minmax(280px, 1fr))`) 적용 |

배운 점
- 출력 포맷을 `<htmlcode>`·`<csscode>` XML 태그로 분리하면 마크다운 설명문 없이 코드만 안전하게 파싱하고 필수 속성(`src`, `alt`, 스타일시트 링크)을 코드로 자동 검증할 수 있다.
- 터미널 미리보기를 앞 12줄로 잘라 출력하면 아래쪽 `<img>` 줄이 안 보여 누락으로 착각할 수 있으므로, 검증 코드 결과와 S3 전체 호출 로그를 함께 대조하는 습관이 중요하다.

## 남은 것

- 4-3절 LangChain으로 RAG 구현(96-104쪽).
