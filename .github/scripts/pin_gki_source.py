#!/usr/bin/env python3
"""Pin Android Common to the exact GKI release commit recorded in kernel-source.lock.

The Android kernel tree is managed by the repo tool. Its project checkout does
not promise a Git remote named 'origin', so fetch directly from the locked URL.
"""
from __future__ import annotations

import argparse
import subprocess
from pathlib import Path

import yaml


def run(args: list[str], cwd: Path | None = None) -> str:
    result = subprocess.run(
        args,
        cwd=cwd,
        check=True,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )
    return result.stdout.strip()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", required=True, type=Path)
    parser.add_argument("--lock", required=True, type=Path)
    args = parser.parse_args()

    lock = yaml.safe_load(args.lock.read_text(encoding="utf-8"))
    baseline = lock["baseline"]
    repository = baseline["repository"].rstrip("/")
    tag = baseline["tag"]
    expected_commit = baseline["commit"].lower()

    common = args.source.resolve() / "common"
    if not common.is_dir():
        raise SystemExit(f"Android Common project directory not found: {common}")

    # Verify that this is a Git project checkout, without assuming a remote name.
    top_level = Path(run(["git", "rev-parse", "--show-toplevel"], cwd=common)).resolve()
    if top_level != common.resolve():
        raise SystemExit(
            f"Unexpected Git project root: expected {common.resolve()}, got {top_level}"
        )

    # Fetch the release tag directly from the locked canonical repository.
    # This works with repo-managed checkouts where 'origin' may not exist.
    run(
        ["git", "fetch", "--force", repository, f"refs/tags/{tag}"],
        cwd=common,
    )
    fetched_commit = run(
        ["git", "rev-parse", "FETCH_HEAD^{commit}"],
        cwd=common,
    ).lower()

    if fetched_commit != expected_commit:
        raise SystemExit(
            f"Release tag mismatch: {tag} resolved to {fetched_commit}, "
            f"but kernel-source.lock requires {expected_commit}"
        )

    run(["git", "checkout", "--detach", expected_commit], cwd=common)
    actual_commit = run(["git", "rev-parse", "HEAD"], cwd=common).lower()
    if actual_commit != expected_commit:
        raise SystemExit(
            f"Checkout verification failed: expected {expected_commit}, got {actual_commit}"
        )

    print(
        f"Pinned Android Common: {tag} "
        f"({actual_commit}) from {repository}"
    )


if __name__ == "__main__":
    main()
