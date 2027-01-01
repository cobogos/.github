#!/usr/bin/env python3
"""Security rules for the workflows and the actions of a repository.

    python3 check_workflows.py [directory of the repository]
"""
import re
import sys
from pathlib import Path


def problems(text, workflow=True):
    """Return what is wrong with one workflow, or with the action.yml of an action."""
    found = []
    for action in re.findall(r"^\s*(?:- )?uses:\s*(\S+)", text, re.MULTILINE):
        if not re.fullmatch(r"[\w./-]+@[0-9a-f]{40}", action) and not action.startswith("./"):
            found.append(f"{action} is not pinned to a commit: a tag can be moved to other code")
    # An expression inside run: would let a branch name or a title run as a command.
    for step in re.split(r"(?m)^\s+- ", text):
        script = re.search(r"(?ms)^\s*run:(.*?)(?=^\s*(?:env|with|if|name|shell|working-directory):|\Z)", step)
        if script and "${{" in script.group(1):
            found.append("a script is built from an expression: give it as a variable, in env")
    if text.count("actions/checkout@") != text.count("persist-credentials: false"):
        found.append("a checkout leaves its credentials behind: use persist-credentials: false")
    if workflow:
        if not re.search(r"(?m)^permissions:\n  contents: read\n(?! )", text):
            found.append("its permissions are not 'contents: read' alone. A job that needs more asks for it")
        if re.search(r"\b(pull_request_target|workflow_run)\b", text):
            found.append("it runs with secrets on code from a fork")
    return found


def main(arguments):
    root = Path(arguments[0] if arguments else ".")
    workflows = sorted((root / ".github/workflows").glob("*.y*ml"))
    actions = sorted(path for path in root.rglob("action.y*ml") if ".git" not in path.parts)
    failed = 0
    for path in workflows + actions:
        for problem in problems(path.read_text(encoding="utf-8"), path in workflows):
            failed += 1
            print(f"{path.relative_to(root)}: {problem}")
    print(f"{len(workflows)} workflows, {len(actions)} actions, {failed} problems")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
