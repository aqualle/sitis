import json


def parse_payload(payload_raw):
    if isinstance(payload_raw, str):
        try:
            return json.loads(payload_raw)
        except json.JSONDecodeError:
            return {}
    return payload_raw or {}
