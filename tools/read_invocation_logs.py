"""S3에 저장된 Bedrock 호출 로그를 읽어 실습 결과를 요약한다.

사용 예:
  python tools/read_invocation_logs.py                      # us-east-1, 최근 24시간
  python tools/read_invocation_logs.py --since 2026-12-11T22:00
  python tools/read_invocation_logs.py --region us-west-2 --full

보여 주는 것: 시각(UTC), 모델, 대화 턴 수, 시스템 프롬프트 유무, 추론 설정,
마지막 사용자 프롬프트, 입력/출력 토큰, 멈춘 이유, 답(기본은 앞 200자).
"""
import argparse
import datetime as dt
import gzip
import json
import sys

import boto3

sys.stdout.reconfigure(encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--region", default="us-east-1")
    ap.add_argument("--since", help="UTC 시각, 예: 2026-12-11T22:00 (기본: 24시간 전)")
    ap.add_argument("--full", action="store_true", help="답 전체 출력")
    a = ap.parse_args()

    since = a.since or (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=1)).strftime("%Y-%m-%dT%H:%M")
    account = boto3.client("sts").get_caller_identity()["Account"]
    bucket = f"bedrock-invocation-logs-{account}-{a.region}"
    s3 = boto3.client("s3", region_name=a.region)
    prefix = f"bedrock/AWSLogs/{account}/BedrockModelInvocationLogs/{a.region}/"

    recs = []
    for page in s3.get_paginator("list_objects_v2").paginate(Bucket=bucket, Prefix=prefix):
        for o in page.get("Contents", []):
            if not o["Key"].endswith(".gz"):
                continue
            body = gzip.decompress(s3.get_object(Bucket=bucket, Key=o["Key"])["Body"].read()).decode()
            recs += [json.loads(line) for line in body.splitlines()]
    recs = sorted((d for d in recs if d["timestamp"] >= since), key=lambda d: d["timestamp"])

    for d in recs:
        ib = d["input"].get("inputBodyJson", {})
        ob = d["output"].get("outputBodyJson", {})
        msgs = ib.get("messages", [])
        prompt = msgs[-1]["content"][0].get("text", "") if msgs else ""
        answer = "".join(c.get("text", "") for c in ob.get("output", {}).get("message", {}).get("content", []))
        print("=" * 60)
        print(d["timestamp"], d["modelId"].split("/")[-1], f"턴 {len(msgs)}", "시스템 프롬프트 있음" if ib.get("system") else "")
        print("설정:", ib.get("inferenceConfig"))
        print("프롬프트:", prompt)
        print("토큰:", d["input"].get("inputTokenCount"), "/", d["output"].get("outputTokenCount"), "멈춘 이유:", ob.get("stopReason"))
        print("답:", answer if a.full else answer[:200], f"({len(answer)}자)")
    if not recs:
        print("로그 없음. 호출 뒤 로그가 S3에 쌓이기까지 몇 분 걸린다.")


if __name__ == "__main__":
    main()
