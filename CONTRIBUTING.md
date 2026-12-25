# Contributing to librarian

## What this project is

Librarian compiles source material into a cited wiki and serves it to people and to agents:
a web app, an HTTP API and an MCP server over the same retrieval. It also holds courses built
on that content. The [README](README.md) shows how to use it.

## What you can contribute

- **Retrieval questions and failures**: a question it answers badly, with the page you
  expected. These become eval cases.
- **A new source connector** under `src/librarian/ingest/`.
- **Corrections to a wiki page or a lesson**, with a source for the correction.
- **Bug fixes** in the Python package or the web app.
- **Integration reports**: you connected an agent over MCP and something was unclear.

## Run it locally

You need Python 3.12 or newer, [uv](https://docs.astral.sh/uv/), and Node for the web app.

```bash
make test                # Python tests
make lint-imports        # package layer rules
cd app && npm test       # web app tests
```

`make help` lists the rest. [docs/code-layout.md](docs/code-layout.md) explains the packages
and which layer may import which. [docs/SANYI.md](docs/SANYI.md) lists what must not change.
[docs/adr/](docs/adr/README.md) records why the larger design choices were made.

## Propose a change

1. Open an issue first, using one of the templates.
2. Branch from `main`. Keep the change to one topic.
3. Add or update a test. A change to retrieval must pass the eval gate (`make eval-gate`);
   CI runs it.
4. Open a pull request. The template asks for a summary and a `Closes #N` line for each issue.

## How it is reviewed

The maintainer reviews every pull request, and CI must pass: lint, types, tests and the
eval gate. A content change is checked against its sources; a claim with no source is not
merged.

Review can be slow. If a week passes with no reply, comment on the pull request.

## Licence

Code contributions are accepted under MIT and content contributions under CC BY 4.0.
[LICENSING.md](LICENSING.md) explains the boundary and the rule for third-party material.

## Conduct

This project follows the [Contributor Covenant, version 2.1](https://www.contributor-covenant.org/version/2/1/code_of_conduct/)
in issues, pull requests and discussions. Be respectful, disagree with ideas and not with
people, and do not publish anyone's private information.

To report someone's behaviour, contact the maintainer
([@ramseywise](https://github.com/ramseywise)) privately, using the contact details on
that GitHub profile. Do not open a public issue for a conduct report. Reports are kept
confidential.

## Security

See [SECURITY.md](SECURITY.md).
