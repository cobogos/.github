#!/bin/bash
# Checks the workflows, the shell scripts, the XML, the JSON, and the Python of a repository, with actionlint,
# pinned by checksum, and what a GitHub runner has. It looks at every file before it says it failed.
#
#   lint.sh [directory of the repository]
set -uo pipefail
VERSION=1.7.12
CHECKSUM=8aca8db96f1b94770f1b0d72b6dddcb1ebb8123cb3712530b08cc387b349a3d8
HERE="$(cd "$(dirname "$0")" && pwd)"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
cd "${1:-.}" || exit 1
failed=0
fail() { echo "FAILED: $1"; failed=1; }

python3 "$HERE/check_workflows.py" . || fail "rules of the workflows"
if [ -d .github/workflows ]; then
  curl -sSfL --retry 3 -o "$WORK/actionlint.tar.gz" \
    "https://github.com/rhysd/actionlint/releases/download/v$VERSION/actionlint_${VERSION}_linux_amd64.tar.gz" || exit 1
  echo "$CHECKSUM  $WORK/actionlint.tar.gz" | sha256sum --check --quiet || exit 1
  tar -xzf "$WORK/actionlint.tar.gz" -C "$WORK" actionlint
  "$WORK/actionlint" || fail "actionlint"
fi

each() { git ls-files -z -- "$1" | xargs -0 --no-run-if-empty "${@:2}" || fail "$1"; }
each '*.sh' shellcheck --severity=warning
each '*.xml' python3 -c 'import sys, xml.dom.minidom as x; [x.parse(name) for name in sys.argv[1:]]'
each '*.json' python3 -c 'import json, sys; [json.load(open(name, encoding="utf-8")) for name in sys.argv[1:]]'
each '*.py' python3 -W error -c 'import sys; [compile(open(name, encoding="utf-8").read(), name, "exec") for name in sys.argv[1:]]'
exit "$failed"
