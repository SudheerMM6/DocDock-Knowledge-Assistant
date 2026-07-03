from __future__ import annotations

import argparse
import json

from app.core.state import APP_STATE
from app.evaluation.ablation import compare_retrievers
from app.evaluation.drift_checks import run_drift_check
from app.evaluation.regression_runner import run_eval
from app.ingestion.seed import seed_sample_documents_if_empty
from app.schemas import EvalRunRequest


def cmd_seed(_: argparse.Namespace) -> int:
    APP_STATE.reset()
    count = seed_sample_documents_if_empty()
    print(json.dumps({"documents_loaded": count, "chunks": len(APP_STATE.chunks)}, indent=2))
    return 0


def cmd_eval(args: argparse.Namespace) -> int:
    seed_sample_documents_if_empty()
    run = run_eval(
        EvalRunRequest(
            dataset=args.dataset,
            retriever_strategy=args.strategy,
            limit=args.limit,
        )
    )
    print(json.dumps(_jsonable(run), indent=2))
    faithfulness_passed = run["scores"].get("faithfulness", 0.0) >= args.min_faithfulness
    return 0 if faithfulness_passed and run["failure_count"] == 0 else 1


def cmd_compare(args: argparse.Namespace) -> int:
    seed_sample_documents_if_empty()
    rows = compare_retrievers(args.dataset, args.limit)
    print(json.dumps([row.model_dump() for row in rows], indent=2))
    return 0


def cmd_drift_check(args: argparse.Namespace) -> int:
    seed_sample_documents_if_empty()
    result = run_drift_check(args.dataset, args.limit)
    print(json.dumps(_jsonable(result), indent=2))
    return 0 if result["status"] == "pass" else 1


def _jsonable(value: object) -> object:
    if isinstance(value, dict):
        return {key: _jsonable(inner) for key, inner in value.items()}
    if isinstance(value, list):
        return [_jsonable(inner) for inner in value]
    if hasattr(value, "isoformat"):
        return value.isoformat()
    return value


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="DocDock Knowledge Assistant local operations")
    subcommands = parser.add_subparsers(dest="command", required=True)

    seed = subcommands.add_parser("seed", help="Load sample support documents into the local index")
    seed.set_defaults(func=cmd_seed)

    eval_cmd = subcommands.add_parser("eval", help="Run the local evaluation harness")
    eval_cmd.add_argument("--dataset", choices=["mini", "golden"], default="mini")
    eval_cmd.add_argument("--strategy", default="hybrid_rerank")
    eval_cmd.add_argument("--limit", type=int, default=None)
    eval_cmd.add_argument("--min-faithfulness", type=float, default=0.8)
    eval_cmd.set_defaults(func=cmd_eval)

    compare = subcommands.add_parser("compare-retrievers", help="Run retrieval ablation")
    compare.add_argument("--dataset", choices=["mini", "golden"], default="mini")
    compare.add_argument("--limit", type=int, default=None)
    compare.set_defaults(func=cmd_compare)

    drift = subcommands.add_parser("drift-check", help="Run eval thresholds as a drift gate")
    drift.add_argument("--dataset", choices=["mini", "golden"], default="golden")
    drift.add_argument("--limit", type=int, default=None)
    drift.set_defaults(func=cmd_drift_check)
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
