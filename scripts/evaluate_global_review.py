#!/usr/bin/env python3
import argparse
from pathlib import Path

from audit_core import default_base_dir
from review_gate import evaluate_site_package, run_review_cycle


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Evaluate audit outputs against the global 20-expert / 20-book gate.")
    parser.add_argument("--site-slug", required=True, help="Site slug, e.g. google.")
    parser.add_argument("--audit-type", choices=["seo", "performance", "security", "all"], default="all")
    parser.add_argument("--base-dir", type=Path, default=default_base_dir())
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if args.audit_type == "all":
        for audit_type in ("seo", "performance", "security"):
            run_review_cycle(args.base_dir, args.site_slug, audit_type)
    else:
        run_review_cycle(args.base_dir, args.site_slug, args.audit_type)
    evaluate_site_package(args.base_dir, args.site_slug)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
