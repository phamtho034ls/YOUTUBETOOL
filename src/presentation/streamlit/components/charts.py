from __future__ import annotations

from collections import Counter
from typing import Any

import streamlit as st

try:
    import plotly.express as px
    import plotly.graph_objects as go
except Exception:  # pragma: no cover
    px = None
    go = None

from src.presentation.streamlit.components.theme import LIFECYCLE_COLORS


def render_lifecycle_chart(rows: list[dict[str, Any]]) -> None:
    data = Counter(str(row.get("lifecycle_stage", "unknown")).lower() for row in rows)
    chart_data = [{"lifecycle": key, "count": value} for key, value in data.items()]
    if px is None:
        st.dataframe(chart_data, use_container_width=True, hide_index=True)
        return
    fig = px.bar(
        chart_data,
        x="lifecycle",
        y="count",
        title="Lifecycle Distribution",
        color="lifecycle",
        color_discrete_map=LIFECYCLE_COLORS,
    )
    st.plotly_chart(fig, use_container_width=True)


def render_competition_heatmap(rows: list[dict[str, Any]]) -> None:
    matrix = []
    for row in rows:
        matrix.extend(
            [
                {"niche": row.get("name", "-"), "metric": "competition_index", "value": float(row.get("competition_index", 0.0))},
                {"niche": row.get("name", "-"), "metric": "ease_to_enter", "value": float(row.get("ease_to_enter", 0.0))},
                {"niche": row.get("name", "-"), "metric": "final_score", "value": float(row.get("final_score", 0.0))},
            ]
        )
    if px is None:
        st.dataframe(matrix, use_container_width=True, hide_index=True)
        return
    fig = px.density_heatmap(
        matrix,
        x="metric",
        y="niche",
        z="value",
        title="Competition & Opportunity Heatmap",
        color_continuous_scale="RdYlGn",
    )
    st.plotly_chart(fig, use_container_width=True)


def render_opportunity_scatter(rows: list[dict[str, Any]]) -> None:
    points = [
        {
            "niche": row.get("name", "-"),
            "ease_to_enter": float(row.get("ease_to_enter", 0.0)),
            "long_term": float(row.get("long_term_opportunity", 0.0)),
            "final_score": float(row.get("final_score", 0.0)),
            "lifecycle": str(row.get("lifecycle_stage", "unknown")),
        }
        for row in rows
    ]
    if px is None:
        st.dataframe(points, use_container_width=True, hide_index=True)
        return
    fig = px.scatter(
        points,
        x="ease_to_enter",
        y="long_term",
        size="final_score",
        color="lifecycle",
        color_discrete_map=LIFECYCLE_COLORS,
        hover_name="niche",
        title="Opportunity Map",
    )
    st.plotly_chart(fig, use_container_width=True)


def render_keyword_cluster_network(niche_name: str, keywords: list[dict[str, Any]], *, chart_key: str) -> str | None:
    if not keywords:
        st.info("No keyword nodes to render.")
        return None
    if go is None:
        st.dataframe(
            [{"keyword": row.get("keyword"), "score": row.get("score"), "stability": row.get("stability_score")} for row in keywords],
            use_container_width=True,
            hide_index=True,
        )
        return None

    max_nodes = min(24, len(keywords))
    nodes = keywords[:max_nodes]
    center_x, center_y = 0.0, 0.0
    node_x: list[float] = [center_x]
    node_y: list[float] = [center_y]
    labels: list[str] = [niche_name]
    colors: list[str] = ["#111827"]
    sizes: list[float] = [28]
    edge_x: list[float] = []
    edge_y: list[float] = []

    import math

    for idx, row in enumerate(nodes):
        angle = (2 * math.pi * idx) / max(1, max_nodes)
        radius = 1.0 + (0.8 * min(1.0, float(row.get("score", 0.0))))
        x = radius * math.cos(angle)
        y = radius * math.sin(angle)
        node_x.append(x)
        node_y.append(y)
        labels.append(str(row.get("keyword", "")))
        colors.append("#2563eb")
        sizes.append(12 + (18 * min(1.0, float(row.get("score", 0.0)))))
        edge_x.extend([center_x, x, None])
        edge_y.extend([center_y, y, None])

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=edge_x,
            y=edge_y,
            mode="lines",
            line=dict(color="#94a3b8", width=1),
            hoverinfo="none",
            showlegend=False,
        )
    )
    fig.add_trace(
        go.Scatter(
            x=node_x,
            y=node_y,
            mode="markers+text",
            marker=dict(size=sizes, color=colors, opacity=0.9, line=dict(width=1, color="#e5e7eb")),
            text=labels,
            customdata=labels,
            textposition="top center",
            hovertemplate="%{text}<extra></extra>",
            showlegend=False,
        )
    )
    fig.update_layout(
        title=f"Keyword Cluster Network - {niche_name}",
        xaxis=dict(visible=False),
        yaxis=dict(visible=False),
        margin=dict(l=10, r=10, t=40, b=10),
        height=450,
    )
    event = st.plotly_chart(
        fig,
        use_container_width=True,
        key=chart_key,
        on_select="rerun",
        selection_mode=("points",),
    )
    points: list[Any] = []
    if event is not None:
        if hasattr(event, "selection") and hasattr(event.selection, "points"):
            points = list(event.selection.points)
        elif isinstance(event, dict):
            points = list(event.get("selection", {}).get("points", []))
    if not points:
        return None
    selected = points[0]
    keyword = None
    if isinstance(selected, dict):
        keyword = selected.get("customdata") or selected.get("text")
    else:
        keyword = getattr(selected, "customdata", None) or getattr(selected, "text", None)
    if not keyword or str(keyword) == niche_name:
        return None
    return str(keyword)
