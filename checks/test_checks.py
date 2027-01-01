"""Run: python3 -m unittest discover checks"""
import contextlib
import io
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE / "commits"), str(HERE / "lint")]
import check_commits  # noqa: E402
import check_workflows  # noqa: E402

SIGN_OFF = "Signed-off-by: Ana Lima <ana@example.org>"
CHECKOUT = "      - uses: actions/checkout@" + "a" * 40 + "\n        with:\n          persist-credentials: false\n"
GOOD = "on: pull_request\npermissions:\n  contents: read\n\njobs:\n  a:\n    steps:\n" + CHECKOUT


class CommitTest(unittest.TestCase):
    def problems(self, message, author="Ana Lima <ana@example.org>"):
        return check_commits.problems(message, author)

    def test_conventional_commit_with_scope_and_sign_off_passes(self):
        for subject in ("feat(tile-grid): close gaps after a tile is removed", "fix(tokens)!: rename the radii"):
            with self.subTest(subject=subject):
                self.assertEqual(self.problems(f"{subject}\n\nWhy: it left holes.\n\n{SIGN_OFF}\n"), [])

    def test_subject_without_type_or_scope_fails(self):
        for subject in ("close gaps", "docs: fix a typo", "feat(): x", "feat(tile grid): x", "wow(tokens): x", "feat(tokens):x"):
            with self.subTest(subject=subject):
                self.assertEqual(len(self.problems(f"{subject}\n\n{SIGN_OFF}\n")), 1)

    def test_missing_sign_off_fails(self):
        self.assertEqual(len(self.problems("feat(tokens): x\n")), 1)

    def test_sign_off_by_someone_else_fails(self):
        self.assertEqual(len(self.problems(f"feat(tokens): x\n\n{SIGN_OFF}\n", "Bia <bia@example.org>")), 1)

    def test_any_other_trailer_fails(self):
        for line in ("Co-Authored-By: Tool <tool@example.org>", "Tool-Session: https://example.org/1"):
            with self.subTest(line=line):
                self.assertEqual(len(self.problems(f"feat(tokens): x\n\n{line}\n{SIGN_OFF}\n")), 1)

    def test_co_author_above_the_last_paragraph_fails(self):
        message = f"feat(tokens): x\n\nCo-authored-by: Tool <tool@example.org>\n\n{SIGN_OFF}\n"
        self.assertEqual(len(self.problems(message)), 1)

    def test_breaking_change_footer_passes(self):
        self.assertEqual(self.problems(f"feat(tokens)!: x\n\nBREAKING CHANGE: names changed\n{SIGN_OFF}\n"), [])

    def test_dependabot_signs_off_with_its_other_address(self):
        message = "ci(deps): bump the actions group\n\nupdated-dependencies:\n- dependency-name: a/b\n...\n\nSigned-off-by: dependabot[bot] <support@github.com>\n"
        self.assertEqual(self.problems(message, check_commits.DEPENDABOT), [])
        self.assertEqual(len(self.problems(message, "Bia <bia@example.org>")), 1)


class WorkflowTest(unittest.TestCase):
    def test_a_workflow_that_follows_the_rules_passes(self):
        self.assertEqual(check_workflows.problems(GOOD + "      - uses: ./checks/lint\n      - run: echo \"$A\"\n        env:\n          A: ${{ github.ref }}\n"), [])

    def test_each_rule_finds_what_breaks_it(self):
        for name, text in {
            "a tag": GOOD + "      - uses: some/action@v1\n",
            "an expression in a script": GOOD + "      - run: echo ${{ github.head_ref }}\n",
            "credentials": GOOD.replace("persist-credentials: false", "fetch-depth: 0"),
            "permissions": GOOD.replace("contents: read", "contents: write"),
            "code of a fork": GOOD.replace("pull_request", "pull_request_target"),
        }.items():
            with self.subTest(name):
                self.assertEqual(len(check_workflows.problems(text)), 1)

    def test_an_action_has_no_permissions_of_its_own(self):
        self.assertEqual(check_workflows.problems("runs:\n  using: composite\n", workflow=False), [])

    def test_this_repository_follows_its_own_rules(self):
        with contextlib.redirect_stdout(io.StringIO()) as said:
            self.assertEqual(check_workflows.main([str(HERE.parent)]), 0, said.getvalue())


if __name__ == "__main__":
    unittest.main()
