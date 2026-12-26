# Amazon Bedrock 학습 기록

『Amazon Bedrock으로 시작하는 실전 생성형 AI 개발』(2024년 12월 기준)을 2026년 Bedrock 콘솔과 boto3로 따라 하는 실습 저장소입니다. 실습 기록은 `docs/`에 있고 GitHub Pages로도 볼 수 있습니다.

## 구조

| 경로 | 내용 |
|---|---|
| `common/config.py` | 리전, 모델 ID 같은 공통 설정 |
| `practice/` | 책 예제를 지금 기준으로 옮긴 실습 코드 |
| `tools/` | 비용 확인, 호출 로깅 설정, 로그 읽기 도구 |
| `docs/` | 실습 기록(GitHub Pages) |

책 원문 스캔·전사본과 계정 정보가 든 개인 기록(`references/`)은 저장소에 넣지 않습니다.

## 실행

```
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
aws sso login
.venv\Scripts\python practice\s1_hello_bedrock.py
.venv\Scripts\python tools\bedrock_cost.py
```

## 진행

| 책 | 상태 |
|---|---|
| 2-2 모델 액세스(45~47쪽) | 콘솔 변경으로 대체 |
| 2-2 플레이그라운드·토큰·구성(48~51쪽) | 완료, [기록](docs/labs/2026-12-12-console-playground.md) |
| 2-2 비교 모드(49쪽) | 완료 |
| 2-2 파일 올리기(49쪽) | 콘솔에 기능 없음, 붙여 넣기로 대체 완료 |
| 2-2 코드 실습(53~59쪽) | 완료(invoke_model·LangChain·Converse 비교), [기록](docs/labs/2026-12-13-api-comparison.md) |
| 2-2 Converse 문서·이미지 블록(58~60쪽) | 완료(CSV 문서 블록·PNG 이미지 분석, Nova Lite), [기록](docs/labs/2026-12-13-api-comparison.md) |
| 3-3 프롬프트 엔지니어링 with Claude(68~73쪽) | 완료(XML 구조화·시스템 프롬프트 유출 콘솔/코드 테스트), [기록](docs/labs/2026-12-13-claude-prompting.md) |
| 3-4 프롬프트 템플릿 예시(74~90쪽) | 완료(요약·3단계 번역 비교·코드 생성 검증), [기록](docs/labs/2026-12-13-prompt-templates.md) |
| 4-3 LangChain으로 RAG 구현(96~104쪽) | 완료(RAG 유무·답변 모델·질문 비교, 벡터 저장소는 인메모리로 대체), [기록](docs/labs/2026-12-25-langchain-rag.md) |
| 4-4 관리형 지식 기반(105~130쪽) | 진행 중(S3 Vectors로 생성·콘솔 테스트·API 호출·메타데이터 필터링 완료, 리소스 삭제 남음), [기록](docs/labs/2026-12-26-knowledge-bases.md) |
