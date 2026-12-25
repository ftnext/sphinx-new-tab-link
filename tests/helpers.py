from __future__ import annotations

import shutil
from typing import TYPE_CHECKING

import turbohtml

if TYPE_CHECKING:
    from pathlib import Path


def prepare_files(test_root: Path, test_tempdir: Path) -> None:
    if not test_tempdir.exists():
        shutil.copytree(test_root, test_tempdir)


def extract_references(html_path: Path):
    contents = html_path.read_text()
    document = turbohtml.parse(contents)
    return document.find_all("a", class_="reference")


def assert_reference_is_external(reference, expected_url: str) -> None:
    assert reference.attrs["href"] == expected_url
    assert_referrer_disabled_reference(reference)


def assert_reference_attributes(reference) -> None:
    assert "external" in reference.attrs["class"]
    assert reference.attrs["target"] == "_blank"


def assert_referrer_disabled_reference(reference) -> None:
    assert_reference_attributes(reference)
    assert reference.attrs["rel"] == ["noreferrer"]


def assert_reference_is_external_with_icon(
    reference, expected_url: str
) -> None:
    assert_reference_is_external(reference, expected_url)
    assert reference.find("svg")


def assert_reference_is_not_external(reference) -> None:
    assert "internal" in reference.attrs["class"]  # not external == internal
    assert "target" not in reference.attrs
    assert "rel" not in reference.attrs


def assert_referrer_enabled_reference(reference) -> None:
    assert_reference_attributes(reference)
    assert "rel" not in reference.attrs


def assert_reference_is_external_with_referrer(
    reference, expected_url: str
) -> None:
    assert reference.attrs["href"] == expected_url
    assert_referrer_enabled_reference(reference)
