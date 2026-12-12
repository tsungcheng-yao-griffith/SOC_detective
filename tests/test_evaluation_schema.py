import json
import unittest

from evaluation_schema import InvalidEvaluation, evaluation_schema, parse_evaluation


def sample_evaluation(summary="Mock evaluation", *, incident=None):
    score_fields = evaluation_schema(incident or {})["properties"]["scores"]["properties"]
    return {
        "scores": {key: field["maximum"] for key, field in score_fields.items()},
        "summary": summary,
        "strengths": [],
        "improvements": [
            {"issue": "The report omits links between its findings.",
             "next_step": "Cite the evidence supporting each finding."},
        ],
        "example_report": "The alert warrants a check of the affected account's sign-in activity.",
    }


class EvaluationSchemaTests(unittest.TestCase):
    def test_strict_schema_and_valid_response(self):
        schema = evaluation_schema({})
        self.assertFalse(schema["additionalProperties"])
        data = sample_evaluation()
        self.assertEqual(set(schema["properties"]), set(data))
        parsed = parse_evaluation(json.dumps(data), {})
        self.assertEqual(parsed["overall_score"], 100)
        self.assertNotIn("scores", parsed)

    def test_score_uses_applicable_weights_and_rounds(self):
        for case, expected in (({}, 94), ({"common_mistakes": ["Example mistake"]}, 93)):
            with self.subTest(case=case):
                data = sample_evaluation(incident=case)
                data["scores"]["conclusion"] = 19
                if case:
                    data["scores"]["common_mistakes"] = 4
                self.assertEqual(parse_evaluation(json.dumps(data), case)["overall_score"], expected)
        data = sample_evaluation()
        data["scores"] = dict.fromkeys(data["scores"], 0)
        self.assertEqual(parse_evaluation(json.dumps(data), {})["overall_score"], 0)

    def test_rejects_malformed_json_and_duplicate_keys(self):
        for content in ("{", "[]", '{"summary": "one", "summary": "two"}'):
            with self.subTest(content=content), self.assertRaises(InvalidEvaluation):
                parse_evaluation(content, {})

    def test_rejects_invalid_structure_and_length(self):
        for name, mutate in {
            "missing": lambda d: d.pop("summary"),
            "wrong type": lambda d: d.update(strengths="text"),
            "missing score": lambda d: d["scores"].pop("conclusion"),
            "excess score": lambda d: d["scores"].update(conclusion=26),
            "negative score": lambda d: d["scores"].update(conclusion=-1),
            "boolean score": lambda d: d["scores"].update(conclusion=True),
            "inapplicable score": lambda d: d["scores"].update(common_mistakes=5),
            "extra field": lambda d: d.update(overall_score=100),
            "too many strengths": lambda d: d.update(strengths=["Specific strength"] * 3),
            "too many improvements": lambda d: d["improvements"].extend(d["improvements"] * 3),
            "missing next step": lambda d: d["improvements"][0].pop("next_step"),
            "overlong field": lambda d: d.update(summary="x" * 501),
            "blank": lambda d: d.update(example_report="   "),
            "control character": lambda d: d.update(summary="Escape \x1b[2J"),
            "feedback word limit": lambda d: d.update(summary="word " * 100, strengths=["word " * 48]),
            "example word limit": lambda d: d.update(example_report="word " * 121),
        }.items():
            with self.subTest(name=name), self.assertRaises(InvalidEvaluation):
                data = sample_evaluation()
                mutate(data)
                parse_evaluation(json.dumps(data), {})

    def test_redacts_json_escaped_credentials_before_returning(self):
        data = sample_evaluation("escaped mock credential")
        raw = json.dumps(data).replace("credential", "\u0063redential")
        parsed = parse_evaluation(raw, {}, secret="mock credential")
        self.assertEqual(parsed["summary"], "escaped [redacted]")
