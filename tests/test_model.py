# SPDX-License-Identifier: AGPL-3.0-or-later

import pytest
from pydantic import Field, ValidationError

from slipstage.manifest.base import Model


class Sample(Model):
    from_: str = Field(alias="from")


def test_reads_the_yaml_name_and_the_python_name() -> None:
    assert Sample.model_validate({"from": "a"}).from_ == "a"
    assert Sample.model_validate({"from_": "a"}).from_ == "a"


def test_strips_whitespace() -> None:
    assert Sample.model_validate({"from": "  a \n"}).from_ == "a"


def test_rejects_unknown_keys() -> None:
    with pytest.raises(ValidationError, match="Extra inputs are not permitted"):
        Sample.model_validate({"from": "a", "nope": 1})


def test_is_frozen() -> None:
    sample = Sample.model_validate({"from": "a"})
    with pytest.raises(ValidationError, match="frozen"):
        sample.from_ = "b"  # type: ignore[misc]
