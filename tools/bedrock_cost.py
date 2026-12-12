"""Bedrock 사용 비용 확인 도구.

기본 동작(무료에 가까움):
  CloudWatch의 AWS/Bedrock 지표(호출 수, 입력·출력 토큰 수)를 모델별로 모아
  아래 PRICES 표의 단가를 곱해 "추정 비용"을 보여 준다. 호출 후 몇 분 안에 반영된다.
  GetMetricData 요금은 지표 1,000개당 0.01달러라 한 번 실행에 0.0001달러 안팎이다.

옵션:
  --days N     최근 N일 (기본: 이번 달 1일부터 지금까지, UTC 기준)
  --budget     AWS Budgets에 잡힌 이번 달 실제 사용액(계정 전체, 무료, 하루 정도 늦게 반영)
  --actual     Cost Explorer로 서비스별 실제 청구액 조회.
               주의: Cost Explorer API는 호출 1번마다 0.01달러가 청구된다.
  --krw RATE   원화 환산 환율(기본 1400, 가정값)

사용 예:
  python tools/bedrock_cost.py
  python tools/bedrock_cost.py --days 1
  python tools/bedrock_cost.py --budget
"""
import argparse
import datetime as dt
import sys

import boto3

sys.stdout.reconfigure(encoding="utf-8")

REGIONS = ["us-east-1", "us-west-2"]  # 실습에 쓴 리전 (common/config.py는 us-west-2)

# 100만 토큰당 달러 (입력, 출력). 출처를 함께 적는다.
# - "pricing": aws pricing get-products (AmazonBedrock, us-east-1)로 2026-12-11 확인
# - "미확인":  AWS 가격 표에서 확인하지 못한 값(Anthropic 공개 정가 기억값, Marketplace 청구)
PRICES = {
    "amazon.nova-micro-v1:0": (0.035, 0.14, "pricing"),
    "amazon.nova-lite-v1:0": (0.06, 0.24, "pricing"),
    "mistral.voxtral-mini-3b-2507": (0.04, 0.04, "pricing"),
    "mistral.ministral-3-3b-instruct": (0.10, 0.10, "pricing"),
    "mistral.ministral-3-8b-instruct": (0.15, 0.15, "pricing"),
    "mistral.ministral-3-14b-instruct": (0.20, 0.20, "pricing"),
    "anthropic.claude-haiku-4-5-20251001-v1:0": (1.00, 5.00, "미확인"),
}


def base_model_id(model_id: str) -> str:
    """us.amazon.nova-micro-v1:0 같은 추론 프로필 ID에서 앞의 지역 접두사를 뗀다."""
    for prefix in ("us.", "eu.", "apac.", "global."):
        if model_id.startswith(prefix):
            return model_id[len(prefix):]
    return model_id


def period(days):
    end = dt.datetime.now(dt.timezone.utc)
    if days:
        start = end - dt.timedelta(days=days)
    else:
        start = end.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    return start, end


def model_ids(cw):
    ids = set()
    for page in cw.get_paginator("list_metrics").paginate(Namespace="AWS/Bedrock", MetricName="Invocations"):
        for m in page["Metrics"]:
            dims = m["Dimensions"]
            if len(dims) == 1 and dims[0]["Name"] == "ModelId":  # ProjectId가 붙은 지표는 중복이라 뺀다
                ids.add(dims[0]["Value"])
    return sorted(ids)


def usage(cw, ids, start, end):
    queries, keys = [], []
    for i, mid in enumerate(ids):
        for j, metric in enumerate(["Invocations", "InputTokenCount", "OutputTokenCount"]):
            qid = f"m{i}_{j}"
            keys.append((qid, mid, metric))
            queries.append({
                "Id": qid,
                "MetricStat": {
                    "Metric": {"Namespace": "AWS/Bedrock", "MetricName": metric,
                               "Dimensions": [{"Name": "ModelId", "Value": mid}]},
                    "Period": 86400, "Stat": "Sum"},
            })
    out = {mid: {"Invocations": 0, "InputTokenCount": 0, "OutputTokenCount": 0} for mid in ids}
    for k in range(0, len(queries), 500):
        resp = cw.get_metric_data(MetricDataQueries=queries[k:k + 500], StartTime=start, EndTime=end)
        vals = {r["Id"]: sum(r["Values"]) for r in resp["MetricDataResults"]}
        for qid, mid, metric in keys[k:k + 500]:
            out[mid][metric] += int(vals.get(qid, 0))
    return out


def main():
    ap = argparse.ArgumentParser(description="Bedrock 사용 비용 확인")
    ap.add_argument("--days", type=int)
    ap.add_argument("--budget", action="store_true")
    ap.add_argument("--actual", action="store_true")
    ap.add_argument("--krw", type=float, default=1400.0)
    a = ap.parse_args()

    start, end = period(a.days)
    print(f"기간(UTC): {start:%Y-%m-%d %H:%M} ~ {end:%Y-%m-%d %H:%M}\n")
    print(f"{'리전':<10} {'모델':<44} {'호출':>5} {'입력토큰':>9} {'출력토큰':>9} {'추정(달러)':>11}  단가 출처")
    total, unknown = 0.0, []
    for region in REGIONS:
        cw = boto3.client("cloudwatch", region_name=region)
        ids = model_ids(cw)
        if not ids:
            continue
        for mid, u in usage(cw, ids, start, end).items():
            if u["Invocations"] == 0 and u["InputTokenCount"] == 0:
                continue
            p = PRICES.get(base_model_id(mid))
            if p:
                cost = u["InputTokenCount"] / 1e6 * p[0] + u["OutputTokenCount"] / 1e6 * p[1]
                total += cost
                cost_s, src = f"{cost:.6f}", p[2]
            else:
                cost_s, src = "?", "단가 미등록"
                unknown.append(mid)
            print(f"{region:<10} {mid:<44} {u['Invocations']:>5} {u['InputTokenCount']:>9} {u['OutputTokenCount']:>9} {cost_s:>11}  {src}")
    print(f"\n추정 합계: {total:.6f}달러 (약 {total * a.krw:.1f}원, 환율 {a.krw:.0f}원 가정, 세금 제외)")
    if unknown:
        print("단가 미등록 모델은 합계에서 빠졌습니다. PRICES에 추가하세요:", ", ".join(unknown))

    if a.budget:
        acct = boto3.client("sts").get_caller_identity()["Account"]
        b = boto3.client("budgets", region_name="us-east-1").describe_budgets(AccountId=acct)
        print("\n[Budgets] 이번 달 계정 전체 실제 사용액(하루 정도 늦게 반영)")
        for x in b.get("Budgets", []):
            spend = x.get("CalculatedSpend", {}).get("ActualSpend", {})
            print(f"  {x['BudgetName']}: {spend.get('Amount', '?')} {spend.get('Unit', '')} / 한도 {x['BudgetLimit']['Amount']}")

    if a.actual:
        print("\n[Cost Explorer] 이 조회에 0.01달러가 청구됩니다.")
        ce = boto3.client("ce", region_name="us-east-1")
        r = ce.get_cost_and_usage(
            TimePeriod={"Start": start.date().isoformat(), "End": (end.date() + dt.timedelta(days=1)).isoformat()},
            Granularity="MONTHLY", Metrics=["UnblendedCost"],
            GroupBy=[{"Type": "DIMENSION", "Key": "SERVICE"}])
        for t in r["ResultsByTime"]:
            for g in t["Groups"]:
                amt = float(g["Metrics"]["UnblendedCost"]["Amount"])
                if amt > 0 and ("Bedrock" in g["Keys"][0] or "Claude" in g["Keys"][0] or "Mistral" in g["Keys"][0]):
                    print(f"  {t['TimePeriod']['Start']} {g['Keys'][0]}: {amt:.6f}달러")


if __name__ == "__main__":
    main()
