#!/usr/bin/env python3
"""Pin the Android Common GKI project to the exact release commit in kernel-source.lock."""
from __future__ import annotations

import argparse
import subprocess
from pathlib import Path

import yaml


def run(args: list[str], cwd: Path | None = None) -> str:
    result = subprocess.run(
        args, cwd=cwd, check=True, text=True,
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT
    )
    return result.stdout.strip()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", required=True, type=Path)
    parser.add_argument("--lock", required=True, type=Path)
    args = parser.parse_args()

    lock = yaml.safe_load(args.lock.read_text(encoding="utf-8"))
    baseline = lock["baseline"]
    expected_url = baseline["repository"].rstrip("/")
    tag = baseline["tag"]
    commit = baseline["commit"]

    source = args.source.resolve()
    common = source / "common"
    if not (common / ".git").exists() and not (common / ".git").is_file():
        raise SystemExit(f"Expected repo project not found: {common}")

    remote = run(["git", "remote", "get-url", "origin"], cwd=common).rstrip("/")
    if remote != expected_url:
        raise SystemExit(
            f"Refusing to pin unexpected repository: expected {expected_url}, got {remote}"
        )

    run(["git", "fetch", "origin", f"refs/tags/{tag}:refs/tags/{tag}"], cwd=common)
    resolved_tag_commit = run(["git", "rev-parse", f"{tag}^{{commit}}"], cwd=common)
    if resolved_tag_commit != commit:
        raise SystemExit(
            f"Tag/lock mismatch: {tag} resolves to {resolved_tag_commit}, lock says {commit}"
        )

    run(["git", "checkout", "--detach", commit], cwd=common)
    actual = run(["git", "rev-parse", "HEAD"], cwd=common)
    if actual != commit:
        raise SystemExit(f"Checkout verification failed: expected {commit}, got {actual}")

    print(f"Pinned Android Common source: {tag} ({actual})")


if __name__ == "__main__":
    main()
