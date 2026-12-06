import pytest

from pytest_exit_code import ExitCode


@pytest.mark.parametrize(
    "skipped_source",
    [
        """
        import pytest

        @pytest.mark.skip
        def test_skipped():
            pass
        """,
        """
        import pytest

        pytest.skip("module skip", allow_module_level=True)
        """,
    ],
    ids=["test-skip", "collection-skip"],
)
@pytest.mark.parametrize(
    "skip_path,expected",
    [
        ("tests/integration", ExitCode.TESTS_PASSED | ExitCode.TESTS_SKIPPED),
        (
            "tests/./integration/test_skipped.py",
            ExitCode.TESTS_PASSED | ExitCode.TESTS_SKIPPED,
        ),
        ("tests/integr", ExitCode.ALL_PASSED),
        ("tests/unit", ExitCode.ALL_PASSED),
    ],
)
def test_skip_path_filters_skipped_bit(pytester, skipped_source, skip_path, expected):
    tests = pytester.mkdir("tests")
    integration = tests / "integration"
    integration.mkdir()
    pytester.makepyfile(test_pass="def test_pass(): pass")
    pytester.makepyfile(**{str(integration / "test_skipped"): skipped_source})

    result = pytester.runpytest(f"--exit-code-skip-path={skip_path}")

    result.assert_outcomes(passed=1, skipped=1)
    assert result.ret == expected


@pytest.mark.parametrize("filename", ["test_first", "test_second"])
def test_skip_paths_can_be_repeated_and_other_bits_are_preserved(pytester, filename):
    pytester.makepyfile(
        **{
            filename: "import pytest\npytest.skip('module skip', allow_module_level=True)"
        },
        test_fail="def test_fail(): assert False",
    )

    result = pytester.runpytest(
        "--exit-code-skip-path=test_first.py",
        f"--exit-code-skip-path={pytester.path / 'test_second.py'}",
    )

    result.assert_outcomes(failed=1, skipped=1)
    assert result.ret == ExitCode.TESTS_FAILED | ExitCode.TESTS_SKIPPED
