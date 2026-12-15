# SPDX-License-Identifier: AGPL-3.0-or-later

from pathlib import Path

import pytest

from slipstage.logger import log_to_file, logger, without_output
from slipstage.settings import Paths


def test_output_filter_and_file_sink(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    assert without_output({"extra": {}})
    assert not without_output({"extra": {"output": True}})
    monkeypatch.setattr(Paths, "log_dir", property(lambda _paths: tmp_path))
    sink = log_to_file("system")
    logger.enable("slipstage")
    try:
        logger.bind(name="slipstage.test").debug("test log")
        assert list((tmp_path / "system").glob("slipstage_*.log"))
    finally:
        logger.remove(sink)
        logger.disable("slipstage")
