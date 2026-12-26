# Amazon Bedrock 학습 기록

2024년에 나온 Bedrock 책의 예제를 2026년 환경에 맞게 고쳐 실행하고, 결과를 모델 호출 로그와 토큰 수로 검증한 실습 저장소입니다.

- 실습 기록 사이트: https://leeyunhome.github.io/bedrock-study/
- 다룬 것: Converse API, 프롬프트 템플릿, LangChain RAG, Bedrock 지식 기반(S3 Vectors), 메타데이터 필터링
- 환경: Python 3.12, boto3, LangChain, AWS `us-west-2`

## 핵심 결과

1. 답이 부족할 때 검색 문제인지 생성 문제인지 로그로 나눴습니다. RAG가 차원 세 개(1,024, 512, 256) 중 1,024만 답했는데, 호출 로그를 보니 나머지 값도 모델에 전달돼 있었습니다. 검색이 아니라 생성 문제였습니다. 같은 문맥에서 질문을 "모두 알려 줘"로 바꾸자 Nova Micro도 세 값을 모두 답했고, 호출 비용은 Claude Haiku 4.5로 바꿨을 때의 약 35분의 1이었습니다. ([기록](docs/labs/2026-12-25-langchain-rag.md))
2. 메타데이터 필터의 효과와 위험을 함께 확인했습니다. 청크 5개를 요청했을 때 필터를 걸자 상관없는 청크가 빠져 정밀도가 0.8에서 1.0이 됐습니다. 필터를 일부러 틀리게 걸자 정답 문서가 통째로 빠져 재현율이 0이 됐습니다. ([기록](docs/labs/2026-12-26-knowledge-bases.md))
3. 결과를 화면이 아니라 로그와 비용으로 확인하는 도구를 만들었습니다. 호출 로그에서 프롬프트, 설정, 토큰, 멈춘 이유를 요약하고, 토큰 지표에 단가를 곱해 사용액을 추정합니다. ([tools/](tools/))

대부분 문서 1~2개와 조건마다 1~2회 실행으로 얻은 결과라 일반화할 수는 없습니다. 실험별 한계는 각 기록에 적었습니다.

## 지식 기반 RAG의 흐름

```mermaid
flowchart LR
    subgraph prep["준비"]
        D["문서 + 꼬리표<br/>(S3)"] --> C["청크로 나누기"] --> E["임베딩<br/>(Titan V2)"] --> V[("S3 Vectors")]
    end
    subgraph ask["질문"]
        Q["질문"] --> R["검색<br/>(메타데이터 필터)"] --> G["답변 생성<br/>(Nova Micro)"] --> A["답 + 출처"]
    end
    V --> R
    G -.-> L["호출 로그(S3)로 검증"]
```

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

교재: 『Amazon Bedrock으로 시작하는 실전 생성형 AI 개발』(2024년 12월 기준)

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
