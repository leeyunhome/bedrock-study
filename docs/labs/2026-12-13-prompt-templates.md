---
title: "3-4 프롬프트 템플릿: 요약 템플릿과 3단계 번역 준비"
---

- 날짜: 2026-12-13 (KST)
- 책: 『Amazon Bedrock으로 시작하는 실전 생성형 AI 개발』 3장 3-4절, 74-80쪽(요약·번역 템플릿)
- 환경: `us-west-2` Python(`.venv`) Converse API
- 모델: Amazon Nova Micro(`us.amazon.nova-micro-v1:0`)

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

## 남은 것

- `practice/s2_4_translation_reflection.py` (3단계 번역 에이전트: 초기 번역 → 전문가 검토 → 수정 번역) 실행 및 비교.
- 3-4절 코드 생성 템플릿(80-90쪽).
