from __future__ import annotations

from typing import TYPE_CHECKING
from urllib.parse import urlparse

from docutils import nodes
from sphinx.util.docutils import ReferenceRole

from sphinx_new_tab_link.core import add_icon_to_reference

if TYPE_CHECKING:
    from sphinx.application import Sphinx


class IconLinkRole(ReferenceRole):
    """Role to create a external link with an icon.

    Of course, opened in new tabs of your browser.

    Usage::

        :icon-link:`title <target>`
    """

    def run(self) -> tuple[list[nodes.Node], list[nodes.system_message]]:
        parse_result = urlparse(self.target)
        if parse_result.scheme:
            node = nodes.reference(
                text=self.title, refuri=self.target, internal=False
            )
            reference_with_icon = add_icon_to_reference(node)
            return [reference_with_icon], []
        else:
            node = nodes.reference(
                text=self.title,
                refuri=f"#{self.target}",
                internal=True,
                icon_link_target=self.target,
            )
            return [node], []


def resolve_icon_link_targets(app: Sphinx, doctree: nodes.document) -> None:
    for ref in doctree.findall(nodes.reference):
        target = ref.get("icon_link_target")
        if target is None:
            continue
        del ref["icon_link_target"]
        if target in doctree.ids:
            continue
        target_id = doctree.nameids.get(nodes.fully_normalize_name(target))
        if target_id is not None:
            target_node = doctree.ids[target_id]
            if not (
                isinstance(target_node, nodes.target)
                and any(
                    key in target_node
                    for key in ("refuri", "refid", "refname")
                )
            ):
                ref["refuri"] = f"#{target_id}"
