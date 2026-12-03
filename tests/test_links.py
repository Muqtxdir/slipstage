# SPDX-License-Identifier: AGPL-3.0-or-later

from collections.abc import Sequence

import pytest
from pydantic import ValidationError

from slipstage.manifest.links import Links


def strings(urls: Sequence[object]) -> list[str]:
    return [str(url) for url in urls]


def test_no_links_by_default() -> None:
    links = Links()
    assert links.website == links.source_code == links.issues == links.contact == links.changelog == []


def test_one_url_or_a_list() -> None:
    links = Links.model_validate({"issues": "https://a.example/x", "changelog": ["https://b.example/y"]})
    assert strings(links.issues) == ["https://a.example/x"]
    assert strings(links.changelog) == ["https://b.example/y"]


def test_urls_are_normalised() -> None:
    assert strings(Links.model_validate({"website": "https://example.com"}).website) == ["https://example.com/"]


@pytest.mark.parametrize("key", ["source-code", "source_code"])
def test_source_code_by_its_yaml_or_python_name(key: str) -> None:
    links = Links.model_validate({key: "https://github.com/example/os"})
    assert strings(links.source_code) == ["https://github.com/example/os"]


@pytest.mark.parametrize(
    ("contact", "becomes"),
    [
        ("me@example.com", "me@example.com"),
        ("https://example.com/team", "https://example.com/team"),
    ],
)
def test_contact_is_an_email_or_a_web_url(contact: str, becomes: str) -> None:
    assert strings(Links.model_validate({"contact": contact}).contact) == [becomes]


@pytest.mark.parametrize(
    ("links", "error"),
    [
        pytest.param({"website": "ftp://example.com"}, "URL scheme should be 'http' or 'https'", id="ftp"),
        pytest.param({"website": "example.com"}, "relative URL without a base", id="no scheme"),
        pytest.param({"website": "me@example.com"}, "relative URL without a base", id="email as website"),
        pytest.param({"contact": "mailto:me@example.com"}, "not a valid email address", id="mailto"),
        pytest.param({"website": []}, "at least 1 item", id="empty list"),
        pytest.param({"homepage": "https://example.com"}, "Extra inputs are not permitted", id="unknown key"),
    ],
)
def test_rejects(links: dict[str, object], error: str) -> None:
    with pytest.raises(ValidationError, match=error):
        Links.model_validate(links)
