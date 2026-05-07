"""AI YouTube Opportunity Intelligence Platform."""

from __future__ import annotations

from datetime import datetime
from typing import Any

import streamlit as st

from src.application.dto.requests import NicheDiscoveryRequestDTO
from src.infrastructure.config.settings import get_settings
from src.presentation.streamlit.api_client import StreamlitApiClient
from src.presentation.streamlit.components.charts import (
    render_competition_heatmap,
    render_keyword_cluster_network,
    render_lifecycle_chart,
    render_opportunity_scatter,
)
from src.presentation.streamlit.components.insight_cards import (
    render_ai_insight_cards,
    render_executive_summary,
    render_explainability_panel,
    render_semantic_legend,
)
from src.presentation.streamlit.components.kpi_cards import render_kpi_cards
from src.presentation.streamlit.components.opportunity_cards import render_opportunity_card, render_recommendation_strip
from src.presentation.streamlit.handlers.run_discovery_handler import RunDiscoveryHandler
from src.presentation.streamlit.view_models.niche_vm import keyword_pattern_groups

COUNTRY_OPTIONS: dict[str, str] = {
    "United States": "US",
    "United Kingdom": "GB",
    "Canada": "CA",
    "Australia": "AU",
    "Japan": "JP",
    "South Korea": "KR",
    "Germany": "DE",
    "France": "FR",
    "India": "IN",
    "Vietnam": "VN",
}
INTENT_OPTIONS = [
    "beginner",
    "budget",
    "educational",
    "entertainment",
    "comparison",
    "tutorial",
    "review",
    "problem-solving",
]
LIFECYCLE_OPTIONS = ["(all)", "emerging", "growing", "stable", "saturated", "declining"]

_settings = get_settings()
_api_client = StreamlitApiClient.from_settings(_settings)
_run_discovery_handler = RunDiscoveryHandler(_api_client)


def _load_api_health_snapshot() -> dict[str, Any]:
    live = _api_client.get_live_health()
    ready = _api_client.get_ready_health()
    snapshot = {
        "live": live,
        "ready": ready,
        "checked_at": datetime.now().strftime("%H:%M:%S"),
    }
    st.session_state["api_health_snapshot"] = snapshot
    return snapshot


def _render_api_health_sidebar() -> dict[str, Any]:
    try:
        if st.button("Refresh API health", use_container_width=True):
            return _load_api_health_snapshot()
        if "api_health_snapshot" not in st.session_state:
            return _load_api_health_snapshot()
        return st.session_state["api_health_snapshot"]
    except Exception as exc:
        st.error(f"Backend API health check failed. {exc}")
        st.stop()


def _enforce_api_ready() -> dict[str, Any]:
    try:
        snapshot = _load_api_health_snapshot()
    except Exception as exc:
        st.error(f"Backend API is unreachable at `{_settings.api_base_url}`. {exc}")
        st.stop()

    live_status = str(snapshot.get("live", {}).get("status", "")).lower()
    ready_status = str(snapshot.get("ready", {}).get("status", "")).lower()
    if live_status != "ok":
        st.error("Backend API liveness check failed. Streamlit is stopped to avoid local fallback.")
        st.stop()
    if ready_status != "ok":
        details = snapshot.get("ready", {}).get("checks", {})
        st.error(f"Backend API is not ready. Dependency checks: {details}")
        st.stop()
    return snapshot


def _recommendations(rows: list[dict[str, Any]]) -> list[dict[str, str]]:
    if not rows:
        return []
    best_now = max(rows, key=lambda item: float(item.get("final_score", 0.0)))
    best_evergreen = max(rows, key=lambda item: float(item.get("long_term_opportunity", 0.0)))
    fast_growth_pool = [row for row in rows if str(row.get("lifecycle_stage", "")).lower() in {"emerging", "growing"}]
    fast_growth = max(fast_growth_pool or rows, key=lambda item: float(item.get("ease_to_enter", 0.0)))
    return [
        {"label": "Best niche to enter now", "name": str(best_now.get("name", "-")), "reason": "Highest composite final score."},
        {
            "label": "Best evergreen opportunity",
            "name": str(best_evergreen.get("name", "-")),
            "reason": "Strong long-term persistence and defensibility.",
        },
        {"label": "Fast growth opportunity", "name": str(fast_growth.get("name", "-")), "reason": "Growing lifecycle with manageable entry."},
    ]


def _search_rows(rows: list[dict[str, Any]], query: str) -> list[dict[str, Any]]:
    if not query.strip():
        return rows
    q = query.strip().lower()
    out: list[dict[str, Any]] = []
    for row in rows:
        hay = f"{row.get('name','')} {row.get('topic','')} {' '.join([str(v) for v in row.get('intents', [])])}".lower()
        if q in hay:
            out.append(row)
    return out


def _render_discovery_controls() -> None:
    st.header("Discovery Run")
    topic_input = st.text_input("Topic", placeholder="e.g. smart home gadgets")
    country_name = st.selectbox("Country", options=list(COUNTRY_OPTIONS.keys()), index=0)
    country_code = COUNTRY_OPTIONS[country_name]
    months_back = st.slider("Data window (months)", min_value=1, max_value=3, value=3, step=1)
    min_keywords = st.slider("Min keywords", min_value=100, max_value=300, value=120, step=10)
    max_keywords = st.slider("Max keywords", min_value=100, max_value=300, value=180, step=10)
    max_results_per_order = st.slider("Videos per strategy", min_value=3, max_value=10, value=6)
    if st.button("Run AI Discovery", type="primary", use_container_width=True):
        if not topic_input.strip():
            st.error("Please enter a topic.")
        elif min_keywords > max_keywords:
            st.error("Min keywords must be <= max keywords.")
        elif not _settings.youtube_api_key:
            st.error("Missing YOUTUBE_API_KEY in .env")
        else:
            try:
                with st.spinner("Running semantic intelligence pipeline..."):
                    result = _run_discovery_handler.handle(
                        NicheDiscoveryRequestDTO(
                            topic=topic_input.strip(),
                            country_code=country_code,
                            country_name=country_name,
                            months_back=months_back,
                            min_keywords=min_keywords,
                            max_keywords=max_keywords,
                            max_results_per_order=max_results_per_order,
                        )
                    )
                st.success(
                    f"Run completed | {result.niches_discovered} niches | {result.keywords_discovered} keywords | "
                    f"{result.videos_indexed} videos."
                )
            except Exception as exc:
                st.error(f"Request failed: {exc}")


def main() -> None:
    st.set_page_config(page_title="AI YouTube Opportunity Intelligence Platform", layout="wide")
    st.title("AI YouTube Opportunity Intelligence Platform")
    st.caption("Discover high-upside niches with explainable semantic intelligence.")
    healthy_snapshot = _enforce_api_ready()
    render_semantic_legend()

    with st.sidebar:
        st.header("API Runtime")
        snapshot = _render_api_health_sidebar()
        live_ok = str(snapshot.get("live", {}).get("status", "")).lower() == "ok"
        ready_ok = str(snapshot.get("ready", {}).get("status", "")).lower() == "ok"
        st.markdown(f"Liveness: {'OK' if live_ok else 'DOWN'}")
        st.markdown(f"Readiness: {'READY' if ready_ok else 'DEGRADED'}")
        st.caption(f"Last check: {snapshot.get('checked_at', healthy_snapshot.get('checked_at', '-'))}")
        st.markdown("---")
        _render_discovery_controls()
        st.markdown("---")
        st.header("Smart Filters")
        topic_options = ["(all)", *_api_client.list_topics()]
        selected_topic = st.selectbox("Topic", options=topic_options, index=0)
        lifecycle_filter = st.selectbox("Lifecycle", options=LIFECYCLE_OPTIONS, index=0)
        selected_intents = st.multiselect("Audience intents", options=INTENT_OPTIONS, default=[])
        min_ease_to_enter = st.slider("Min ease-to-enter", min_value=0.0, max_value=1.0, value=0.0, step=0.05)
        min_score = st.slider("Min base score", min_value=0.0, max_value=1.0, value=0.0, step=0.05)
        search_term = st.text_input("Search niche", placeholder="type niche, topic, intent...")

    topic_filter = None if selected_topic == "(all)" else selected_topic
    rows = _api_client.list_niches(
        {
            "topic": topic_filter,
            "lifecycle_stage": None if lifecycle_filter == "(all)" else lifecycle_filter,
            "intents": selected_intents,
            "min_ease_to_enter": min_ease_to_enter,
            "min_score": min_score,
            "min_stability": 0.0,
            "max_competition": 1.0,
            "order_by": "score",
        }
    )
    rows = _search_rows(rows, search_term)
    if not rows:
        st.info("No niches match current filters. Try broadening filters or run a new discovery.")
        return

    if "selected_niche_id" not in st.session_state:
        st.session_state["selected_niche_id"] = int(rows[0]["id"])

    total = len(rows)
    emerging = len([row for row in rows if str(row.get("lifecycle_stage", "")).lower() in {"emerging", "growing"}])
    low_comp = len([row for row in rows if float(row.get("competition_index", 1.0)) <= 0.45])
    avg_final = sum(float(row.get("final_score", 0.0)) for row in rows) / max(1, total)
    render_kpi_cards(
        [
            ("Niches in scope", str(total), "Filtered result set"),
            ("Avg final score", f"{avg_final:.2f}", "Composite opportunity signal"),
            ("Emerging/Growing", str(emerging), "Lifecycle momentum"),
            ("Low competition", str(low_comp), "Competition index <= 0.45"),
            ("Intent coverage", str(len({i for row in rows for i in row.get('intents', [])})), "Distinct audience intents"),
        ]
    )
    render_ai_insight_cards(rows)

    tabs = st.tabs(
        [
            "Overview",
            "Opportunities",
            "Recommendations",
            "Competition",
            "Monetization",
            "Trends & Lifecycle",
            "Explainability",
            "Deep Dive",
        ]
    )

    with tabs[0]:
        st.subheader("Market Overview")
        render_executive_summary(rows)
        c1, c2 = st.columns(2)
        with c1:
            render_lifecycle_chart(rows)
        with c2:
            render_opportunity_scatter(rows)
        st.subheader("Top Opportunities Snapshot")
        st.dataframe(
            [
                {
                    "niche": row.get("name"),
                    "lifecycle": row.get("lifecycle_stage"),
                    "final_score": round(float(row.get("final_score", 0.0)), 3),
                    "ease_to_enter": round(float(row.get("ease_to_enter", 0.0)), 3),
                    "long_term": round(float(row.get("long_term_opportunity", 0.0)), 3),
                }
                for row in sorted(rows, key=lambda item: float(item.get("final_score", 0.0)), reverse=True)[:10]
            ],
            hide_index=True,
            use_container_width=True,
        )

    with tabs[1]:
        st.subheader("Top Opportunities")
        render_recommendation_strip(_recommendations(rows))
        st.markdown("---")
        top_rows = sorted(rows, key=lambda item: float(item.get("final_score", 0.0)), reverse=True)[:12]
        card_cols = st.columns(3)
        for idx, row in enumerate(top_rows):
            with card_cols[idx % 3]:
                open_clicked = render_opportunity_card(row, key_prefix="platform")
                if open_clicked:
                    st.session_state["selected_niche_id"] = int(row["id"])
                    st.success(f"Selected deep dive: {row.get('name')}. Open tab 'Deep Dive'.")

    with tabs[2]:
        st.subheader("Recommendation Engine")
        bundle = _api_client.list_recommendations(topic=topic_filter, country_code=None, limit=10)
        st.markdown("### Best Niches")
        st.dataframe(
            [
                {
                    "niche": item["label"],
                    "final_score": round(float(item["breakdown"]["final_score"]), 3),
                    "confidence": round(float(item["confidence_score"]), 3),
                    "entry_difficulty": item["entry_difficulty"],
                    "saturation_risk": round(float(item["saturation_risk"]), 3),
                    "reason": item["recommendation_reason"],
                }
                for item in bundle.get("best_niches", [])
            ],
            hide_index=True,
            use_container_width=True,
        )
        st.markdown("### Best Keywords")
        st.dataframe(
            [
                {
                    "keyword": item["label"],
                    "final_score": round(float(item["breakdown"]["final_score"]), 3),
                    "confidence": round(float(item["confidence_score"]), 3),
                    "effort": round(float(item["estimated_effort"]), 3),
                    "reason": item["recommendation_reason"],
                }
                for item in bundle.get("best_keywords", [])[:20]
            ],
            hide_index=True,
            use_container_width=True,
        )
        c_left, c_right = st.columns(2)
        with c_left:
            st.markdown("### Best Opportunities")
            st.dataframe(
                [
                    {
                        "opportunity": item["label"],
                        "final_score": round(float(item["breakdown"]["final_score"]), 3),
                        "monetization": round(float(item["monetization_potential"]), 3),
                        "entry_difficulty": item["entry_difficulty"],
                    }
                    for item in bundle.get("best_opportunities", [])
                ],
                hide_index=True,
                use_container_width=True,
            )
        with c_right:
            st.markdown("### Easiest Markets to Enter")
            st.dataframe(
                [
                    {
                        "market": item["label"],
                        "entry_ease": round(float(item["breakdown"]["entry_ease"]), 3),
                        "risk": round(float(item["breakdown"]["risk_score"]), 3),
                        "confidence": round(float(item["confidence_score"]), 3),
                    }
                    for item in bundle.get("easiest_markets", [])
                ],
                hide_index=True,
                use_container_width=True,
            )

    with tabs[3]:
        st.subheader("Competition Intelligence")
        render_competition_heatmap(rows)
        low_comp_rows = sorted(rows, key=lambda item: float(item.get("competition_index", 1.0)))[:8]
        st.markdown("### Low competition opportunities")
        st.dataframe(
            [
                {
                    "niche": row.get("name"),
                    "competition_index": round(float(row.get("competition_index", 0.0)), 3),
                    "ease_to_enter": round(float(row.get("ease_to_enter", 0.0)), 3),
                    "reason": row.get("competition_reason", ""),
                }
                for row in low_comp_rows
            ],
            hide_index=True,
            use_container_width=True,
        )

    with tabs[4]:
        st.subheader("Monetization Insights")
        st.dataframe(
            [
                {
                    "niche": row.get("name"),
                    "long_term_opportunity": round(float(row.get("long_term_opportunity", 0.0)), 3),
                    "content_scalability": round(float(row.get("content_scalability", 0.0)), 3),
                    "suggested_action": row.get("opportunities", ""),
                }
                for row in sorted(rows, key=lambda item: float(item.get("long_term_opportunity", 0.0)), reverse=True)[:12]
            ],
            hide_index=True,
            use_container_width=True,
        )

    with tabs[5]:
        st.subheader("Trend Persistence & Lifecycle")
        render_opportunity_scatter(rows)
        st.markdown("### Emerging niches")
        emerging_rows = [row for row in rows if str(row.get("lifecycle_stage", "")).lower() in {"emerging", "growing"}]
        st.dataframe(
            [
                {
                    "niche": row.get("name"),
                    "lifecycle": row.get("lifecycle_stage"),
                    "long_term": round(float(row.get("long_term_opportunity", 0.0)), 3),
                    "final_score": round(float(row.get("final_score", 0.0)), 3),
                }
                for row in emerging_rows
            ],
            hide_index=True,
            use_container_width=True,
        )

    with tabs[6]:
        st.subheader("Explainability Panels")
        explain_choice = st.selectbox(
            "Select niche",
            options=[int(row["id"]) for row in rows],
            format_func=lambda value: next((str(item.get("name")) for item in rows if int(item["id"]) == value), str(value)),
        )
        explain_row = next((row for row in rows if int(row["id"]) == int(explain_choice)), rows[0])
        render_explainability_panel(explain_row)

    with tabs[7]:
        st.subheader("Deep Dive")
        selected_niche_id = int(st.session_state.get("selected_niche_id", rows[0]["id"]))
        selected = next((row for row in rows if int(row["id"]) == selected_niche_id), rows[0])
        st.markdown(f"## {selected.get('name')}")
        render_explainability_panel(selected)
        st.caption(f"Lifecycle: {selected.get('lifecycle_stage', 'unknown')} | Intents: {', '.join(selected.get('intents', []))}")

        keywords = _api_client.list_keywords_for_niche(int(selected["id"]))
        st.markdown("### Keyword clusters")
        selected_keyword = render_keyword_cluster_network(
            str(selected.get("name", "Niche")),
            keywords,
            chart_key=f"cluster_network_{selected_niche_id}",
        )
        if selected_keyword:
            st.success(f"Filtering videos by clicked keyword node: {selected_keyword}")
        patterns = keyword_pattern_groups([str(item.get("keyword", "")) for item in keywords])
        st.dataframe([{"pattern": name, "count": count} for name, count in patterns], hide_index=True, use_container_width=True)
        keywords_to_show = keywords[:20]
        if selected_keyword:
            filtered_keywords = [
                item for item in keywords_to_show if str(item.get("keyword", "")).strip().lower() == selected_keyword.strip().lower()
            ]
            if filtered_keywords:
                keywords_to_show = filtered_keywords
        for kw in keywords_to_show:
            with st.expander(
                f"{kw.get('keyword')} | score {float(kw.get('score',0.0)):.2f} | stability {float(kw.get('stability_score',0.0)):.2f}",
                expanded=False,
            ):
                videos = _api_client.list_videos_for_keyword(int(kw["id"]))
                st.dataframe(
                    [
                        {
                            "title": video.get("title"),
                            "channel": video.get("channel_title"),
                            "views": video.get("views"),
                            "views_per_day": round(float(video.get("views_per_day", 0.0)), 2),
                        }
                        for video in videos
                    ],
                    hide_index=True,
                    use_container_width=True,
                )
