"""AWS Lambda entry point for incident triage.

Same logic as incident_triage.py, packaged for Lambda: a CloudWatch
alarm (via SNS) invokes this function, it classifies the event and
returns the triage summary. In a real deployment the summary would be
posted to Slack / a ticketing queue — that sink is deliberately left
out here so the function has no external side effects in the demo.
"""
import json

from incident_triage import classify, render


def handler(event, context=None):
    # SNS wraps the alarm JSON in Records[0].Sns.Message; accept both forms.
    payload = event
    records = event.get("Records") if isinstance(event, dict) else None
    if records:
        message = records[0].get("Sns", {}).get("Message", "{}")
        payload = json.loads(message) if isinstance(message, str) else message
    triage = classify(payload if isinstance(payload, dict) else {})
    return {"statusCode": 200, "body": json.dumps({"triage": render(triage)})}
