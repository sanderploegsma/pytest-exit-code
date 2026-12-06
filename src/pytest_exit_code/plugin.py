from os.path import abspath
from pathlib import Path

import pytest

from pytest_exit_code import ExitCode

stash_key = pytest.StashKey["ExitCodePlugin"]()


class ExitCodePlugin:
    def __init__(
        self, rootpath: Path, skip_paths: tuple[Path, ...], *, show_skipped: bool
    ) -> None:
        self.exit_code = ExitCode.ALL_PASSED
        self.rootpath = rootpath
        self.skip_paths = skip_paths
        self.skipped_nodeids: set[str] | None = set() if show_skipped else None

    def _record_skip(self, nodeid: str) -> None:
        if self.skip_paths:
            path = Path(abspath(self.rootpath / nodeid.partition("::")[0]))
            if not any(path.is_relative_to(prefix) for prefix in self.skip_paths):
                return
        self.exit_code |= ExitCode.TESTS_SKIPPED
        if self.skipped_nodeids is not None:
            self.skipped_nodeids.add(nodeid)

    @pytest.hookimpl
    def pytest_collectreport(self, report: pytest.CollectReport) -> None:
        if report.failed:
            self.exit_code |= ExitCode.TESTS_ERRORED
        if report.skipped:
            self._record_skip(report.nodeid)

    @pytest.hookimpl
    def pytest_runtest_logreport(self, report: pytest.TestReport) -> None:
        if report.passed and report.when in ["call"]:
            if hasattr(report, "wasxfail"):
                self.exit_code |= ExitCode.TESTS_XPASSED
            else:
                self.exit_code |= ExitCode.TESTS_PASSED

        if report.failed:
            if report.when in ["setup", "teardown"]:
                self.exit_code |= ExitCode.TESTS_ERRORED
            else:
                self.exit_code |= ExitCode.TESTS_FAILED

        if report.skipped:
            if hasattr(report, "wasxfail"):
                self.exit_code |= ExitCode.TESTS_XFAILED
            else:
                self._record_skip(report.nodeid)

    @pytest.hookimpl
    def pytest_terminal_summary(self, terminalreporter) -> None:
        if self.skipped_nodeids:
            terminalreporter.write_sep("=", "Skipped test IDs")
            for nodeid in sorted(self.skipped_nodeids):
                terminalreporter.write_line(nodeid)

    @pytest.hookimpl
    def pytest_sessionfinish(self, session: pytest.Session, exitstatus: int) -> None:
        if exitstatus not in (
            pytest.ExitCode.OK,
            pytest.ExitCode.TESTS_FAILED,
            pytest.ExitCode.NO_TESTS_COLLECTED,
        ):
            return

        if self.exit_code > ExitCode.TESTS_PASSED:
            session.exitstatus = self.exit_code
        else:
            session.exitstatus = ExitCode.ALL_PASSED


def pytest_addoption(parser: pytest.Parser) -> None:
    group = parser.getgroup("exit-code")
    group.addoption(
        "--exit-code-skip-path",
        action="append",
        default=[],
        metavar="PATH",
        help="Set the skipped bit only for skips in this file or directory. "
        "Relative paths are based on the pytest root directory. Repeat to add paths.",
    )
    group.addoption(
        "--exit-code-show-skipped",
        action="store_true",
        help="List the pytest node IDs that set the skipped bit.",
    )


def pytest_configure(config: pytest.Config) -> None:
    skip_paths = tuple(
        Path(abspath(config.rootpath / path))
        for path in config.getoption("exit_code_skip_path")
    )
    plugin = ExitCodePlugin(
        config.rootpath,
        skip_paths,
        show_skipped=config.getoption("exit_code_show_skipped"),
    )
    config.stash[stash_key] = plugin
    # Must not clash with the "exit_code" entry-point name in pyproject.toml.
    config.pluginmanager.register(plugin, "exit_code_plugin")


def pytest_unconfigure(config: pytest.Config) -> None:
    if plugin := config.stash.get(stash_key, None):
        config.pluginmanager.unregister(plugin)
