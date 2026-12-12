import re

import pytest

from pytest_exit_code import ExitCode


@pytest.mark.parametrize("show_skipped", [False, True])
def test_skip_summary_lists_matching_node_ids(pytester, show_skipped):
    integration = pytester.mkdir("integration")
    pytester.makepyfile(
        **{
            str(integration / "test_b_collection"): """
                import pytest

                pytest.skip("module skip", allow_module_level=True)
            """,
            str(integration / "test_a_runtime"): """
                import pytest

                @pytest.mark.skip
                @pytest.mark.parametrize("case", ["second", "first"])
                def test_golden(case):
                    pass

                @pytest.mark.xfail
                def test_expected_failure():
                    assert False
            """,
        },
        test_unit="""
            import pytest

            @pytest.mark.skip
            def test_unit():
                pass
        """,
    )
    args = ["--exit-code-skip-path=integration"]
    if show_skipped:
        args.append("--exit-code-show-skipped")

    result = pytester.runpytest(*args)

    result.assert_outcomes(skipped=4, xfailed=1)
    assert result.ret == ExitCode.TESTS_SKIPPED | ExitCode.TESTS_XFAILED
    nodeids = [
        "integration/test_a_runtime.py::test_golden[first]",
        "integration/test_a_runtime.py::test_golden[second]",
        "integration/test_b_collection.py",
    ]
    if show_skipped:
        result.stdout.re_match_lines(
            [
                r"^=+ Skipped test IDs =+$",
                *(f"^{re.escape(nodeid)}$" for nodeid in nodeids),
            ],
            consecutive=True,
        )
        for nodeid in nodeids:
            assert result.stdout.lines.count(nodeid) == 1
    else:
        assert "Skipped test IDs" not in result.stdout.str()
    assert "test_unit.py::test_unit" not in result.stdout.lines
    assert (
        "integration/test_a_runtime.py::test_expected_failure"
        not in result.stdout.lines
    )
