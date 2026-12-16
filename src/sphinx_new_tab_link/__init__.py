from pathlib import Path

from docutils import nodes
from sphinx.application import Sphinx
from sphinx.util.typing import ExtensionMetadata
from sphinxcontrib.kasane import new_translator_class_for_builder

from sphinx_new_tab_link.core import add_icon_to_reference
from sphinx_new_tab_link.roles import IconLinkRole, resolve_icon_link_targets

__VERSION__ = "0.8.3"


def add_static_path(app: Sphinx) -> None:
    if app.builder.format != "html":
        return

    static_path = Path(__file__).parent / "static"
    app.config.html_static_path.append(str(static_path))


class NewTabLinkHTMLTranslatorMixin:
    """Patched translator to open an external link in a new tab of the browser.

    ref: https://stackoverflow.com/a/67153583
    """

    def starttag(self, node: nodes.Node, tagname: str, *args, **atts):
        if (
            tagname == "a"
            and "target" not in atts
            and (
                "external" in atts.get("class", "")
                or "external" in atts.get("classes", [])
            )
        ):
            assert isinstance(node, nodes.reference)
            atts["target"] = "_blank"
            if not self.builder.config.new_tab_link_enable_referrer:  # type: ignore[attr-defined]  # noqa: E501
                atts["rel"] = "noreferrer"
            if self.builder.config.new_tab_link_show_external_link_icon:  # type: ignore[attr-defined]  # noqa: E501
                node = add_icon_to_reference(node)
        return super().starttag(node, tagname, *args, **atts)  # type: ignore[misc]  # noqa: E501


def setup(app: Sphinx) -> ExtensionMetadata:
    app.add_config_value("new_tab_link_show_external_link_icon", False, "html")
    app.add_config_value("new_tab_link_enable_referrer", False, "html")
    app.add_role("icon-link", IconLinkRole())
    app.add_css_file("sphinx-new-tab-link.css")
    app.connect("doctree-read", resolve_icon_link_targets)

    html_translator_handler = new_translator_class_for_builder(
        "html", NewTabLinkHTMLTranslatorMixin, "NewTabLinkHTMLTranslator"
    )
    app.connect("builder-inited", add_static_path)
    app.connect("builder-inited", html_translator_handler)

    return ExtensionMetadata(version=__VERSION__, parallel_read_safe=True)
