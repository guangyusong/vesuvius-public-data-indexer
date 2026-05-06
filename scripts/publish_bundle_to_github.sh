#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'USAGE'
Usage:
  scripts/publish_bundle_to_github.sh <git-remote-url> [branch]

Publishes the verified local git bundle to an existing GitHub repository.

Arguments:
  git-remote-url  Destination repository URL, for example:
                  git@github.com:OWNER/vesuvius-public-data-indexer.git
                  https://github.com/OWNER/vesuvius-public-data-indexer.git
  branch          Branch to push. Defaults to main.

Requirements:
  - The destination repository must already exist.
  - Local git credentials must already be configured for the remote URL.
  - Run from the repository root.
USAGE
}

if [[ "${1:-}" == "-h" || "${1:-}" == "--help" || $# -lt 1 || $# -gt 2 ]]; then
  usage
  if [[ $# -lt 1 || $# -gt 2 ]]; then
    exit 2
  fi
  exit 0
fi

remote_url="$1"
branch="${2:-main}"
bundle="dist/vesuvius-2026-data-indexer-2026-05-06.bundle"

if [[ ! -f "$bundle" ]]; then
  echo "Missing bundle: $bundle" >&2
  echo "Run: git bundle create $bundle --all" >&2
  exit 1
fi

if [[ -n "$(git status --short)" ]]; then
  echo "Working tree is not clean; commit or stash changes before publishing." >&2
  git status --short >&2
  exit 1
fi

git bundle verify "$bundle" >/dev/null

workdir="$(mktemp -d)"
cleanup() {
  rm -rf "$workdir"
}
trap cleanup EXIT

git clone "$bundle" "$workdir/repo"
(
  cd "$workdir/repo"
  python3 scripts/verify_submission_package.py
  git remote add origin "$remote_url"
  git push -u origin "HEAD:$branch"
)

cat <<EOF
Published bundle to:
  $remote_url

Pushed branch:
  $branch

Use the public repository URL in:
  reports/2026-05-06_progress_prize_form_answers.md
EOF
