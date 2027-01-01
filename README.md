# .github

What every repository of [CobogOS](https://github.com/cobogos/cobogos) shares: the documents a contributor looks for, and the checks a pull request passes.

| Path | What it is | How it reaches the others |
|---|---|---|
| `CODE_OF_CONDUCT.md`, `SECURITY.md` | The only copies | GitHub shows them in every public repository that has none |
| `CONTRIBUTING.md`, `.github/PULL_REQUEST_TEMPLATE.md`, `.github/ISSUE_TEMPLATE/` | For the repositories without their own | The same |
| `checks/` | Three checks: `commits`, `secrets`, and `lint` | Each workflow names them, at one commit |
| `profile/` | The page of the organization | GitHub shows it at [github.com/cobogos](https://github.com/cobogos) |

`profile/cover.svg` is a copy of `brand/cover-readme.svg` of `cobogos`. `profile/screens.webp` is a copy of `brand/screens/system.webp` of `cobogos`: four screens of CobogOS running in the emulator, in the dark theme and the Accent Cobogó, taken on 2027-01-01. Both are made for CobogOS.

## Using the checks

```yaml
- uses: cobogos/.github/checks/lint@<commit> # v1.0.0
```

| Check | Finds | Needs |
|---|---|---|
| `commits` | A commit, or a title of a pull request, that is not a Conventional Commit with a scope; a commit without the sign-off of its author, or with another trailer | `fetch-depth: 0`, and a pull request |
| `secrets` | Passwords, keys, and tokens in any commit, with Gitleaks | `fetch-depth: 0` |
| `lint` | Workflows that break the security rules in `checks/lint/check_workflows.py` or actionlint; mistakes in shell scripts; XML, JSON, and Python that cannot be read | Nothing |

[The workflow of this repository](./.github/workflows/checks.yml) is the example to copy, with [`dependabot.yml`](./.github/dependabot.yml).

## Changing one

1. Change it with its test, and run `python3 -m unittest discover checks`.
2. Once it is on `main`, give it a version: `git tag -s v1.1.0 -m v1.1.0`, and a release on GitHub.
3. Every week Dependabot looks for a new version and opens a pull request in each repository that uses the checks. Nothing changes there before it lands.

A new repository also gets a line in [`repositories.json`](https://github.com/cobogos/cobogos/blob/main/docs/repositories.md#settings-on-github), which gives it its rules.

## License

[Apache 2.0](./LICENSE). The Code of Conduct is the Contributor Covenant, under the terms it states.
