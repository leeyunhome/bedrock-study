"""Bedrock 모델 호출 로깅을 켜고, 로그를 7일 뒤 자동 삭제하도록 설정한다.

리전마다 같은 리전의 S3 버킷이 필요하므로 리전별로 버킷을 하나씩 만든다.
- 버킷 이름: bedrock-invocation-logs-<계정ID>-<리전>
- 퍼블릭 접근 차단, 이 계정의 Bedrock만 로그 경로에 쓰기 허용
- 수명 주기: 7일 뒤 삭제, 끊긴 멀티파트 업로드는 1일 뒤 정리
- 텍스트만 기록(이미지·임베딩·영상 끔)

끄려면: aws bedrock delete-model-invocation-logging-configuration --region <리전>
"""
import json
import sys

import boto3

sys.stdout.reconfigure(encoding="utf-8")

REGIONS = ["us-east-1", "us-west-2"]
EXPIRE_DAYS = 7
ACCOUNT = boto3.client("sts").get_caller_identity()["Account"]

for region in REGIONS:
    bucket = f"bedrock-invocation-logs-{ACCOUNT}-{region}"
    s3 = boto3.client("s3", region_name=region)
    try:
        if region == "us-east-1":
            s3.create_bucket(Bucket=bucket)
        else:
            s3.create_bucket(Bucket=bucket, CreateBucketConfiguration={"LocationConstraint": region})
        print(region, "버킷 생성", bucket)
    except s3.exceptions.BucketAlreadyOwnedByYou:
        print(region, "버킷 있음", bucket)

    s3.put_public_access_block(Bucket=bucket, PublicAccessBlockConfiguration={
        "BlockPublicAcls": True, "IgnorePublicAcls": True,
        "BlockPublicPolicy": True, "RestrictPublicBuckets": True})

    s3.put_bucket_policy(Bucket=bucket, Policy=json.dumps({
        "Version": "2012-10-17",
        "Statement": [{
            "Sid": "AmazonBedrockLogsWrite",
            "Effect": "Allow",
            "Principal": {"Service": "bedrock.amazonaws.com"},
            "Action": ["s3:PutObject"],
            "Resource": [f"arn:aws:s3:::{bucket}/bedrock/AWSLogs/{ACCOUNT}/BedrockModelInvocationLogs/*"],
            "Condition": {
                "StringEquals": {"aws:SourceAccount": ACCOUNT},
                "ArnLike": {"aws:SourceArn": f"arn:aws:bedrock:{region}:{ACCOUNT}:*"},
            },
        }],
    }))

    s3.put_bucket_lifecycle_configuration(Bucket=bucket, LifecycleConfiguration={"Rules": [{
        "ID": f"expire-after-{EXPIRE_DAYS}-days",
        "Filter": {"Prefix": ""},
        "Status": "Enabled",
        "Expiration": {"Days": EXPIRE_DAYS},
        "AbortIncompleteMultipartUpload": {"DaysAfterInitiation": 1},
    }]})

    br = boto3.client("bedrock", region_name=region)
    br.put_model_invocation_logging_configuration(loggingConfig={
        "s3Config": {"bucketName": bucket, "keyPrefix": "bedrock"},
        "textDataDeliveryEnabled": True,
        "imageDataDeliveryEnabled": False,
        "embeddingDataDeliveryEnabled": False,
        "videoDataDeliveryEnabled": False,
    })
    print(region, "로깅 켬:", br.get_model_invocation_logging_configuration().get("loggingConfig", {}).get("s3Config"))
