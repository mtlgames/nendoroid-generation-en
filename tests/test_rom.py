"""The dump in rom/ is the supported one (skipped on a clone without it)."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import check_rom  # noqa: E402
from paths import ROM  # noqa: E402


@pytest.mark.skipif(not ROM.is_file(), reason="no dump in rom/")
def test_supported_dump():
    check_rom.check()


def test_rom_sha1_names_the_dump():
    listing = (check_rom.ROOT / "rom.sha1").read_text(encoding="utf-8")
    assert ROM.relative_to(check_rom.ROOT).as_posix() in listing
