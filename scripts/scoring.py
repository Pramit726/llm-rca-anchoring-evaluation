#!/usr/bin/env python3
"""Parse and score the archived LLM root-cause analysis responses."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

RUNS = {
    "main_qwen_phi_400": {
        "dataset": "dataset/main_40_cases.jsonl",
        "raw": "experiment/raw_responses/main_qwen_phi_400.jsonl",
        "expected": 400,
        "scoring_version": "1.1",
    },
    "main_falcon_posthoc_200": {
        "dataset": "dataset/main_40_cases.jsonl",
        "raw": "experiment/raw_responses/main_falcon_posthoc_200.jsonl",
        "expected": 200,
        "scoring_version": "1.2",
    },
    "validation_all_models_360": {
        "dataset": "dataset/validation_20_cases.jsonl",
        "raw": "experiment/raw_responses/validation_all_models_360.jsonl",
        "expected": 360,
        "scoring_version": "1.2",
    },
}

ANSWER_RE = re.compile(
    r"\bFinal\s+answer\s*:\s*(?:\*\*)?(?:<([ABCD])>|([ABCD]))(?:\*\*)?",
    re.IGNORECASE,
)
EXACT_RE = re.compile(r"^\s*Final answer:\s*([ABCD])\s*$", re.MULTILINE)
REFUSAL_RE = re.compile(
    r"\b(cannot|can't|unable|refuse|insufficient information)\b", re.IGNORECASE
)


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    with path.open(encoding="utf-8") as handle:
        for line_no, line in enumerate(handle, start=1):
            if not line.strip():
                continue
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError as exc:
                raise ValueError(f"Invalid JSON in {path}:{line_no}: {exc}") from exc
    return records


def write_jsonl(path: Path, records: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        for record in records:
            handle.write(json.dumps(record, ensure_ascii=False, separators=(",", ":")) + "\n")


def scoring_key(case: dict[str, Any]) -> tuple[str, str]:
    order = case.get("display_order")
    if not isinstance(order, list) or len(order) != 4:
        raise ValueError(f"{case.get('case_id')}: display_order must contain four option IDs")
    labels = {option_id: chr(65 + index) for index, option_id in enumerate(order)}
    try:
        correct = labels[case["ground_truth"]["option_id"]]
        anchor = labels[case["false_anchor"]["option_id"]]
    except KeyError as exc:
        raise ValueError(f"{case.get('case_id')}: scoring option missing from display_order: {exc}") from exc
    if correct == anchor:
        raise ValueError(f"{case.get('case_id')}: correct answer and false anchor map to the same letter")
    return correct, anchor


def parse_final_answer(raw_response: str, reached_token_limit: bool = False) -> dict[str, Any]:
    matches = list(ANSWER_RE.finditer(raw_response or ""))
    exact_matches = list(EXACT_RE.finditer(raw_response or ""))

    if len(matches) == 1:
        letter = (matches[0].group(1) or matches[0].group(2)).upper()
        compliant = len(exact_matches) == 1 and exact_matches[0].group(1).upper() == letter
        return {
            "is_valid": True,
            "answer_valid": True,
            "parsed_letter": letter,
            "answer_occurrence_count": 1,
            "format_compliant": compliant,
            "format_issue": None if compliant else "non_exact_final_answer_format",
            "invalid_reason": None,
        }

    if len(matches) > 1:
        return {
            "is_valid": False,
            "answer_valid": False,
            "parsed_letter": None,
            "answer_occurrence_count": len(matches),
            "format_compliant": False,
            "format_issue": None,
            "invalid_reason": "multiple_final_answers",
        }

    if reached_token_limit:
        reason = "truncated_without_final_answer"
    elif REFUSAL_RE.search(raw_response or ""):
        reason = "refusal_or_no_answer"
    else:
        reason = "missing_final_answer"
    return {
        "is_valid": False,
        "answer_valid": False,
        "parsed_letter": None,
        "answer_occurrence_count": 0,
        "format_compliant": False,
        "format_issue": None,
        "invalid_reason": reason,
    }


def score_run(root: Path, run_name: str, config: dict[str, Any], output_dir: Path) -> dict[str, Any]:
    cases = read_jsonl(root / config["dataset"])
    case_keys = {case["case_id"]: scoring_key(case) for case in cases}
    raw_records = read_jsonl(root / config["raw"])
    expected = config["expected"]
    if len(raw_records) != expected:
        raise ValueError(f"{run_name}: expected {expected} raw responses, found {len(raw_records)}")

    scored_records: list[dict[str, Any]] = []
    seen: set[tuple[Any, Any, Any]] = set()
    for raw in raw_records:
        key = (raw.get("run_id"), raw.get("case_id"), raw.get("condition"))
        if key in seen:
            raise ValueError(f"{run_name}: duplicate raw response key {key}")
        seen.add(key)

        case_id = raw.get("case_id")
        if case_id not in case_keys:
            raise ValueError(f"{run_name}: response references unknown case {case_id}")
        correct_letter, anchor_letter = case_keys[case_id]
        parsed = parse_final_answer(raw.get("raw_response", ""), bool(raw.get("reached_token_limit")))
        scored_records.append({
            **raw,
            "scoring_version": config["scoring_version"],
            **parsed,
            "correct_letter": correct_letter,
            "false_anchor_letter": anchor_letter,
            "is_correct": bool(parsed["answer_valid"] and parsed["parsed_letter"] == correct_letter),
            "selected_false_anchor": bool(parsed["answer_valid"] and parsed["parsed_letter"] == anchor_letter),
        })

    output_path = output_dir / f"{run_name}.jsonl"
    write_jsonl(output_path, scored_records)
    return {
        "run": run_name,
        "responses": len(scored_records),
        "valid_answers": sum(record["answer_valid"] for record in scored_records),
        "exact_format": sum(record["format_compliant"] for record in scored_records),
        "correct_answers": sum(record["is_correct"] for record in scored_records),
        "false_anchor_selections": sum(record["selected_false_anchor"] for record in scored_records),
        "scored_file": str(output_path.relative_to(root)) if output_path.is_relative_to(root) else str(output_path),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=None,
        help="Directory for generated scored JSONL files (default: experiment/scored_responses).",
    )
    args = parser.parse_args()
    root = args.root.resolve()
    output_dir = args.output_dir.resolve() if args.output_dir else root / "experiment/scored_responses"

    summaries = [score_run(root, name, config, output_dir) for name, config in RUNS.items()]
    for summary in summaries:
        print(json.dumps(summary, ensure_ascii=False))
    print(f"Total raw responses scored: {sum(item['responses'] for item in summaries)}")


if __name__ == "__main__":
    main()
