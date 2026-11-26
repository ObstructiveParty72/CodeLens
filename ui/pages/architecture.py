"""Compact, interactive architecture explorer based on static local imports."""
from pathlib import Path
import json
import streamlit as st

from ui.services.dependency_graph import build_dependency_graph


def _package(path: str) -> str:
    parts = Path(path).parts
    return parts[0] if len(parts) > 1 else "(root)"


def render(repository: str | None):
    st.title("Architecture")
    st.caption("A lightweight map of local imports. Select a module or file to inspect its connections; source code is never executed.")

    if not repository or not Path(repository).is_dir():
        st.info("Select an available local repository in the Index page first.")
        return

    root = str(Path(repository).resolve())
    cached = st.session_state.get("architecture_graph")
    if not cached or cached.get("root") != root:
        with st.spinner("Building the dependency map..."):
            try:
                cached = build_dependency_graph(root)
                st.session_state["architecture_graph"] = cached
            except Exception as exc:
                st.error(f"Could not analyze dependencies: {exc}")
                return

    nodes = cached.get("nodes", [])
    edges = cached.get("edges", [])
    if not nodes:
        st.info("No supported source files were found.")
        return

    package_names = sorted({_package(node["id"]) for node in nodes})
    package_counts = {name: sum(_package(n["id"]) == name for n in nodes) for name in package_names}
    metric_a, metric_b, metric_c = st.columns(3)
    metric_a.metric("Source files", len(nodes))
    metric_b.metric("Local imports", len(edges))
    metric_c.metric("Modules", len(package_names))

    selected_package = st.selectbox(
        "Focus module",
        ["All modules"] + package_names,
        format_func=lambda name: name if name == "All modules" else f"{name} · {package_counts[name]} files",
        key="architecture_package",
    )

    visible_nodes = nodes if selected_package == "All modules" else [
        n for n in nodes if _package(n["id"]) == selected_package
    ]
    visible_ids = {n["id"] for n in visible_nodes}
    visible_edges = [
        e for e in edges
        if (selected_package == "All modules"
            or (e["source"] in visible_ids and e["target"] in visible_ids))
    ]

    if selected_package == "All modules" and len(visible_nodes) > 45:
        st.caption("Showing a simplified overview. Choose a module above to see its detailed internal connections.")
        # Package-level edges make the overview readable.
        package_edges = sorted({
            (_package(e["source"]), _package(e["target"]))
            for e in edges if _package(e["source"]) != _package(e["target"])
        })
        dot = ["digraph CodeLens {", "rankdir=LR;", 'node [shape=box, style="rounded,filled", fillcolor="#f7e9e6", color="#b87980", fontname="Arial"];']
        for name in package_names:
            dot.append(f"{json.dumps(name)};")
        for source, target in package_edges:
            dot.append(f"{json.dumps(source)} -> {json.dumps(target)};")
        dot.append("}")
    else:
        dot = ["digraph CodeLens {", "rankdir=LR;", 'node [shape=box, style="rounded,filled", fillcolor="#fffaf8", color="#c9a5a3", fontname="Arial"];']
        for node in visible_nodes:
            dot.append(f"{json.dumps(node['id'])} [label={json.dumps(node['id'])}];")
        for edge in visible_edges:
            dot.append(f"{json.dumps(edge['source'])} -> {json.dumps(edge['target'])};")
        dot.append("}")

    if visible_edges or (selected_package == "All modules" and len(visible_nodes) > 45):
        st.graphviz_chart("\\n".join(dot), use_container_width=True)
    else:
        st.info("No local imports connect files inside this selection.")

    st.subheader("Inspect a file")
    choices = [n["id"] for n in visible_nodes]
    preferred = st.session_state.get("code_explorer_file")
    default_index = choices.index(preferred) if preferred in choices else 0
    chosen = st.selectbox("Source file", choices, index=default_index, key=f"architecture_file_{selected_package}")
    incoming = sorted(e["source"] for e in edges if e["target"] == chosen)
    outgoing = sorted(e["target"] for e in edges if e["source"] == chosen)
    left, right = st.columns(2)
    with left:
        st.markdown(f"**Imports ({len(outgoing)})**")
        if outgoing:
            for item in outgoing:
                st.code(item, language=None)
        else:
            st.caption("No local files imported.")
    with right:
        st.markdown(f"**Imported by ({len(incoming)})**")
        if incoming:
            for i, item in enumerate(incoming):
                if st.button(f"↗ {item}", key=f"arch_in_{chosen}_{i}", use_container_width=True):
                    st.session_state["code_explorer_file"] = item
                    st.session_state["page"] = "Code Explorer"
                    st.rerun()
        else:
            st.caption("No local files import this file.")

    if outgoing:
        st.markdown("**Open an imported dependency**")
        dep_cols = st.columns(min(3, len(outgoing)))
        for i, item in enumerate(outgoing):
            with dep_cols[i % len(dep_cols)]:
                if st.button(f"{item}", key=f"arch_out_{chosen}_{i}", use_container_width=True):
                    st.session_state["code_explorer_file"] = item
                    st.session_state["page"] = "Code Explorer"
                    st.rerun()
    nav_col, _ = st.columns([1, 4])
    with nav_col:
        if st.button("Open selected file", type="primary"):
            st.session_state["code_explorer_file"] = chosen
            st.session_state["page"] = "Code Explorer"
            st.rerun()

    with st.expander("Show raw dependency list"):
        if edges:
            st.dataframe(visible_edges if selected_package != "All modules" else edges,
                         use_container_width=True, hide_index=True)
        else:
            st.caption("No local dependency edges detected.")
