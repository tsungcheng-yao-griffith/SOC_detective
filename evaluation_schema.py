"""Schema and response validation for AI feedback."""

import json


SCORE_LIMITS = {
    "key_evidence": 30,
    "conclusion": 25,
    "recommended_response": 20,
    "investigation_quality": 20,
    "common_mistakes": 5,
}


class InvalidEvaluation(ValueError):
    """A provider response did not meet the evaluation contract."""


def _object(**properties):
    return {
        "type": "object", "properties": properties, "required": list(properties),
        "additionalProperties": False,
    }


def _text(limit=500):
    return {"type": "string", "minLength": 1, "maxLength": limit}


def _array(items, maximum):
    return {"type": "array", "items": items, "maxItems": maximum}


def _score_limits(incident):
    return {
        key: maximum for key, maximum in SCORE_LIMITS.items()
        if key != "common_mistakes" or incident.get("common_mistakes")
    }


def evaluation_schema(incident):
    """Build the strict provider schema for the learning summary."""
    return _object(
        summary=_text(),
        strengths=_array(_text(250), 2),
        improvements=_array(_object(issue=_text(250), next_step=_text(250)), 3),
        example_report=_text(1000),
        scores=_object(**{
            key: {"type": "integer", "minimum": 0, "maximum": maximum}
            for key, maximum in _score_limits(incident).items()
        }),
    )


def _matches(value, schema):
    """Validate the small JSON Schema subset generated above."""
    kind = schema["type"]
    if kind == "object":
        return (
            isinstance(value, dict) and value.keys() == schema["properties"].keys()
            and all(_matches(value[key], item) for key, item in schema["properties"].items())
        )
    if kind == "array":
        return (isinstance(value, list) and len(value) <= schema["maxItems"]
                and all(_matches(item, schema["items"]) for item in value))
    if kind == "string":
        if not isinstance(value, str):
            return False
        return (
            bool(value.strip()) and schema["minLength"] <= len(value) <= schema["maxLength"]
            and all(character.isprintable() or character in "\n\t" for character in value)
        )

    if kind == "integer":
        return type(value) is int and schema["minimum"] <= value <= schema["maximum"]


def _unique_object(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise InvalidEvaluation("Duplicate JSON property.")
    return result


def _redact(value, secret):
    if isinstance(value, str):
        return value.replace(secret, "[redacted]")
    if isinstance(value, list):
        return [_redact(item, secret) for item in value]
    if isinstance(value, dict):
        return {key: _redact(item, secret) for key, item in value.items()}
    return value


def parse_evaluation(content, incident, *, secret=None):
    """Return validated feedback and the locally calculated overall score."""
    try:
        data = json.loads(content, object_pairs_hook=_unique_object)
    except (ValueError, TypeError, RecursionError) as error:
        raise InvalidEvaluation("Invalid evaluation JSON.") from error
    if not _matches(data, evaluation_schema(incident)):
        raise InvalidEvaluation("Evaluation does not match the schema.")

    feedback = [data["summary"], *data["strengths"]]
    for improvement in data["improvements"]:
        feedback.extend((improvement["issue"], improvement["next_step"]))
    if sum(len(part.split()) for part in feedback) > 150 or len(data["example_report"].split()) > 120:
        raise InvalidEvaluation("Feedback or example report exceeds the word limit.")
    earned = sum(data.pop("scores").values())
    maximum = sum(_score_limits(incident).values())
    data["overall_score"] = (200 * earned + maximum) // (2 * maximum)
    return _redact(data, secret) if secret else data
