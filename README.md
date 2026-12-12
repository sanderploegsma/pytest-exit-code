# pytest-exit-code [![PyPi version][pypi-version-badge]][pypi-project] [![Python versions][pypi-pyversions-badge]][pypi-project]

A [pytest] plugin that overrides the built-in exit codes to retain more information about the test results.

## Features

This plugin changes the exit code returned by running `pytest`.
The exit codes can range from `0` to `63` and are a combination of the following bitwise flags:

| Flag | Description                     |
| ---- | ------------------------------- |
| `0`  | All tests passed.               |
| `1`  | One or more tests passed.       |
| `2`  | One or more tests failed.       |
| `4`  | One or more tests errored.      |
| `8`  | One or more tests were skipped. |
| `16` | One or more tests xfailed.      |
| `32` | One or more tests xpassed.      |

So:

- An exit code of `2` means that all tests failed.
- An exit code of `6` means that all tests either failed or errored.
- An exit code of `7` indicates that the result contains a mix of passed, failed and errored tests.

Pytest keeps its native exit code for interrupted sessions, internal errors, and usage errors.
With `--continue-on-collection-errors`, collection errors set the errored bit.

Use `--exit-code-skip-path` to count skips only in selected files or directories:

```sh
pytest --exit-code-skip-path=tests/integration
```

Paths are relative to the pytest root directory unless absolute. Repeat the
option to include multiple paths. The filter applies to skips during collection
and test execution. Other outcome flags are unaffected.

Add `--exit-code-show-skipped` to print the unique node IDs that set the skipped
bit in pytest's terminal summary. The list includes collection skips and
individual parametrized tests. Expected failures are excluded.

## Installation

```sh
$ pip install pytest-exit-code
```

## Contributing

Contributions are very welcome.
This project uses [uv] for development. Before you submit a pull request, please run the tests and linters:

```sh
$ uv run pytest
$ uv run ruff check
$ uv run ruff format --check
```

## Releasing

The version is derived from the git tag by [setuptools-scm].
To release, create a GitHub Release with a new tag in the form `vX.Y.Z`; the release workflow builds the package and publishes it to PyPI.

## License

Distributed under the terms of the [Apache Software License 2.0] license, `pytest-exit-code` is free and open source software.

[Apache Software License 2.0]: https://www.apache.org/licenses/LICENSE-2.0
[pypi-project]: https://pypi.org/project/pytest-exit-code
[pypi-version-badge]: https://img.shields.io/pypi/v/pytest-exit-code.svg
[pypi-pyversions-badge]: https://img.shields.io/pypi/pyversions/pytest-exit-code.svg
[pytest]: https://github.com/pytest-dev/pytest
[uv]: https://docs.astral.sh/uv/
[setuptools-scm]: https://setuptools-scm.readthedocs.io/
