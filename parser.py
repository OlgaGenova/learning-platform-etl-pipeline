import ast
from datetime import datetime, timezone
import logging


def parse_record(record):
    try:
        user_id = record.get("lti_user_id")
        created_at = record.get("created_at")

        if not user_id:
            raise ValueError("Missing lti_user_id")

        if not created_at:
            raise ValueError("Missing created_at")

        passback = ast.literal_eval(record["passback_params"])

        return {
            "user_id": user_id,
            "oauth_consumer_key": passback.get("oauth_consumer_key"),
            "lis_result_sourcedid": passback.get("lis_result_sourcedid"),
            "lis_outcome_service_url": passback.get("lis_outcome_service_url"),
            "is_correct": record.get("is_correct"),
            "attempt_type": record.get("attempt_type"),
            "created_at": datetime.fromisoformat(created_at).replace(
                tzinfo=timezone.utc
            )
        }

    except Exception as err:
        raise ValueError(f"Error parsing record: {err}") from err


def parse_data(data):
    parsed_records = []

    parsing_stats = {
        "total_records": len(data),
        "parsed_records": 0,
        "skipped_records": 0,
        "errors": {}
    }

    for item in data:
        try:
            parsed_record = parse_record(item)

        except Exception as err:
            reason = str(err)

            parsing_stats["skipped_records"] += 1
            parsing_stats["errors"][reason] = (
                parsing_stats["errors"].get(reason, 0) + 1
            )

            continue

        parsed_records.append(parsed_record)
        parsing_stats["parsed_records"] += 1

    logging.info(f"Parsing statistics: {parsing_stats}")

    return parsed_records, parsing_stats