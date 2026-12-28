import importlib.util
from pathlib import Path

import pytest

SPEC = importlib.util.spec_from_file_location("check_repo", Path(__file__).resolve().parent.parent / "tools" / "check_repo.py")
check_repo = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(check_repo)

W = "work"   # in pieces, so that the check does not find this file


@pytest.mark.parametrize("line", [f"open('{W}/exp/rx.txt')", f'D="{W}/data/"', f"sys.path.insert(0,'./{W}/exp')", "A='/home/" + "claude/night/'"])
def test_a_path_of_the_old_machine_is_found(line):
    assert check_repo.MACHINE.search(line)


@pytest.mark.parametrize("line", ["open(WORK/'data/x.csv')", "# they work/ed", "'framework/x'", "D+'england/work/x.csv'"])
def test_other_paths_are_not(line):
    assert not check_repo.MACHINE.search(line)
