from __future__ import annotations

from typing import TYPE_CHECKING

import pytest
import turbohtml

from .helpers import (
    assert_reference_is_external,
    assert_reference_is_external_with_icon,
    assert_reference_is_not_external,
    extract_references,
)

if TYPE_CHECKING:
    from pathlib import Path


@pytest.fixture
def builder() -> str:
    return "html"


@pytest.fixture
def directory_name() -> str:
    return "roles"


def test_see_external_link_with_icon(built_html_path: Path) -> None:
    references = extract_references(built_html_path)

    ref = references[1]
    assert_reference_is_external_with_icon(ref, "https://httpbin.org/")
    assert ref.text == "httpbin"


def test_see_one_icon_with_role_and_automatic_icons(
    make_app, builder: str, prepared_srcdir: Path
) -> None:
    app = make_app(
        builder,
        srcdir=prepared_srcdir,
        confoverrides={"new_tab_link_show_external_link_icon": True},
    )
    app.build()
    references = extract_references(app.outdir / "index.html")
    ordinary, explicit, internal = references[:3]

    assert_reference_is_external_with_icon(ordinary, "https://example.com/")
    assert len(ordinary.find_all("svg")) == 1
    assert_reference_is_external_with_icon(explicit, "https://httpbin.org/")
    assert len(explicit.find_all("svg")) == 1
    assert_reference_is_not_external(internal)
    assert not internal.find("svg")


def test_see_internal_link_without_icon(built_html_path: Path) -> None:
    references = extract_references(built_html_path)

    ref = references[2]
    assert_reference_is_not_external(ref)
    assert not ref.find("svg")


def test_internal_link_points_to_section(built_html_path: Path) -> None:
    document = turbohtml.parse(built_html_path.read_text())
    ref = document.select_one("a.reference.internal")
    target = document.find(id="ref-to-section1")

    assert isinstance(ref, turbohtml.Element)
    assert isinstance(target, turbohtml.Element)
    assert ref.attrs["href"] == f"#{target.attrs['id']}"


def test_internal_link_preserves_direct_id(built_html_path: Path) -> None:
    document = turbohtml.parse(built_html_path.read_text())
    ref = document.find("a", text="Custom anchor")

    assert isinstance(ref, turbohtml.Element)
    assert document.find(id="custom_ID") is not None
    assert ref.attrs["href"] == "#custom_ID"


def test_regression_1(built_html_path: Path) -> None:
    references = extract_references(built_html_path)

    ref = references[0]
    assert_reference_is_external(ref, "https://example.com/")
