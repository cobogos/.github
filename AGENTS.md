# .github

What every repository of CobogOS shares. Read [README.md](./README.md) first. The rules of the project are in `AGENTS.md` of the [cobogos](https://github.com/cobogos/cobogos) repository and apply here.

- A check changed here reaches every repository. It arrives with a test that shows what it finds and what it lets pass.
- A tool from outside is pinned by version and checksum, and an action by commit.
- Run `python3 -m unittest discover checks`.
