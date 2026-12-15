from docutils import nodes

from sphinx_new_tab_link.extras import external_link_icon_html


def add_icon_to_reference(node: nodes.reference) -> nodes.reference:
    icon = external_link_icon_html()
    if not any(
        isinstance(child, nodes.raw)
        and child.get("format") == "html"
        and child.astext() == icon
        for child in node.children
    ):
        node.append(nodes.raw(text=icon, format="html"))
    return node
