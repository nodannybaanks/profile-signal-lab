from pathlib import Path

from signal_lab.profile_validation import validate_profile


PUBLIC = Path(__file__).resolve().parents[4] / "DannyBaanks" / ".worktrees" / "profile-readme"


def test_public_profile_is_publishable() -> None:
    report = validate_profile(PUBLIC, Path(__file__).resolve().parents[1])
    assert report.valid, report.errors
