"""Bedrock 실습 공통 설정 파일.

리전과 모델 ID를 한 곳에서 관리하여 모든 예제에서 일관되게 참조합니다.
"""

REGION = "us-west-2"

# 저비용 기본 대화 모델 (Amazon Nova Micro)
NOVA_MICRO_MODEL_ID = "us.amazon.nova-micro-v1:0"

# 문서·이미지 멀티모달 저비용 모델 (Amazon Nova Lite)
NOVA_LITE_MODEL_ID = "us.amazon.nova-lite-v1:0"

# 소형 Claude 모델 (Claude Haiku 4.5)
CLAUDE_HAIKU_MODEL_ID = "us.anthropic.claude-haiku-4-5-20251001-v1:0"

# 기본 채팅 모델
CHAT_MODEL_ID = NOVA_MICRO_MODEL_ID

# 임베딩 모델 (4장 RAG용, 1024차원)
EMBED_MODEL_ID = "amazon.titan-embed-text-v2:0"
