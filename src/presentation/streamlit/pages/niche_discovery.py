"""Decision-first niche dashboard page."""

from __future__ import annotations

from datetime import datetime
from typing import Any

import streamlit as st

try:
    import plotly.express as px
except Exception:  # pragma: no cover
    px = None

from src.application.dto.requests import NicheDiscoveryRequestDTO
from src.infrastructure.config.settings import get_settings
from src.presentation.streamlit.api_client import StreamlitApiClient
from src.presentation.streamlit.handlers.run_discovery_handler import RunDiscoveryHandler
from src.presentation.streamlit.view_models.niche_vm import (
    bucket_label,
    compute_opportunity_scores,
    generate_insight_label,
    is_small_niche,
    keyword_pattern_groups,
    label_color,
    summarize_niche,
)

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


def _render_top_cards(top_rows: list[dict[str, Any]], opportunity_map: dict[int, float]) -> None:
    st.subheader("Top Niche Opportunities")
    cols = st.columns(min(5, max(1, len(top_rows))))
    for idx, row in enumerate(top_rows):
        opp = opportunity_map.get(int(row["id"]), 0.0)
        stability_label = bucket_label(float(row.get("stability_score", 0.0)))
        competition_quality = float(row.get("competition_score", 0.0))
        competition_label = bucket_label(1.0 - competition_quality)
        insight = row.get("insight_label", "Stable Income")
        bg = label_color(insight)
        with cols[idx % len(cols)]:
            st.markdown(
                f"""
<div style="background:{bg};padding:12px;border-radius:10px;border:1px solid #d1d5db;">
  <div style="font-weight:700;margin-bottom:6px;">{row['name']}</div>
  <div style="font-size:22px;font-weight:700;">{opp:.1f}/10</div>
  <div style="font-size:12px;">Opportunity Score</div>
  <div style="margin-top:6px;font-size:13px;">Stability: <b>{stability_label}</b></div>
  <div style="font-size:13px;">Competition: <b>{competition_label}</b></div>
  <div style="margin-top:8px;font-size:13px;">{insight}</div>
</div>
""",
                unsafe_allow_html=True,
            )
            st.progress(max(0.0, min(1.0, opp / 10.0)))


def _render_scatter(niches: list[dict[str, Any]], opportunity_map: dict[int, float]) -> None:
    st.subheader("Niche Map - Gold Zone")
    if not niches:
        st.info("No niches available for chart.")
        return

    data = []
    for row in niches:
        opp = opportunity_map.get(int(row["id"]), 0.0)
        low_comp_advantage = 1.0 - float(row.get("competition_index", 1.0))
        data.append(
            {
                "name": row["name"],
                "stability": float(row.get("stability_score", 0.0)),
                "competition_advantage": low_comp_advantage,
                "insight_label": row.get("insight_label", ""),
                "opportunity_score": opp,
            }
        )

    if px is None:
        st.warning("Plotly is unavailable; install `plotly` to enable scatter chart.")
        st.dataframe(data, use_container_width=True, hide_index=True)
        return

    fig = px.scatter(
        data,
        x="competition_advantage",
        y="stability",
        color="insight_label",
        size="opportunity_score",
        hover_name="name",
        title="Top-right area = GOLD ZONE",
        labels={
            "competition_advantage": "Competition Advantage (right = lower competition)",
            "stability": "Stability",
        },
    )
    fig.add_hrect(y0=0.67, y1=1.0, fillcolor="lightgreen", opacity=0.12, line_width=0)
    fig.add_vrect(x0=0.67, x1=1.0, fillcolor="lightgreen", opacity=0.12, line_width=0)
    st.plotly_chart(fig, use_container_width=True)


def main() -> None:
    st.set_page_config(page_title="Niche Decision Dashboard", layout="wide")
    st.title("Niche Decision Dashboard")
    st.caption("Answer the key question: Which niche should I do next?")
    healthy_snapshot = _enforce_api_ready()

    with st.sidebar:
        st.header("API Runtime")
        snapshot = _render_api_health_sidebar()
        live_ok = str(snapshot.get("live", {}).get("status", "")).lower() == "ok"
        ready_ok = str(snapshot.get("ready", {}).get("status", "")).lower() == "ok"
        st.markdown(f"Liveness: {'OK' if live_ok else 'DOWN'}")
        st.markdown(f"Readiness: {'READY' if ready_ok else 'DEGRADED'}")
        st.caption(f"Last check: {snapshot.get('checked_at', healthy_snapshot.get('checked_at', '-'))}")
        st.markdown("---")
        st.header("Discovery Run")
        topic_input = st.text_input("Topic", placeholder="e.g. smart home gadgets")
        country_name = st.selectbox("Country", options=list(COUNTRY_OPTIONS.keys()), index=0)
        country_code = COUNTRY_OPTIONS[country_name]
        months_back = st.slider("Data window (months)", min_value=1, max_value=3, value=3, step=1)
        min_keywords = st.slider("Min keywords", min_value=100, max_value=300, value=120, step=10)
        max_keywords = st.slider("Max keywords", min_value=100, max_value=300, value=180, step=10)
        max_results_per_order = st.slider("Videos per strategy", min_value=3, max_value=10, value=6)

        if st.button("Run Niche Discovery", type="primary", use_container_width=True):
            if not topic_input.strip():
                st.error("Please enter a topic.")
            elif min_keywords > max_keywords:
                st.error("Min keywords must be <= max keywords.")
            elif not _settings.youtube_api_key:
                st.error("Missing YOUTUBE_API_KEY in .env")
            else:
                try:
                    with st.spinner("Running niche discovery pipeline..."):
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
                        "Done: "
                        f"{result.country_name} ({result.country_code}), last {result.months_back} month(s) | "
                        f"{result.niches_discovered} niches, {result.keywords_discovered} keywords, "
                        f"{result.videos_indexed} videos, {result.gold_candidates} gold candidates."
                    )
                except Exception as exc:
                    st.error(f"Request failed: {exc}")

        st.markdown("---")
        st.header("Business Filters")
        topic_options = ["(all)", *_api_client.list_topics()]
        selected_topic = st.selectbox("Topic", options=topic_options, index=0)
        min_opportunity = st.slider("Opportunity Score > X", min_value=0.0, max_value=10.0, value=0.0, step=0.1)
        only_low_competition = st.checkbox("Only Low Competition", value=False)
        only_high_stability = st.checkbox("Only High Stability", value=False)
        only_small_niche = st.checkbox("Only Small Niche (views/day < threshold)", value=False)
        small_niche_threshold = st.slider("Small niche threshold (avg views/day)", 50, 5_000_000, 800, 50)
        st.markdown("---")
        st.header("Semantic Filters")
        lifecycle_filter = st.selectbox("Lifecycle Stage", options=LIFECYCLE_OPTIONS, index=0)
        selected_intents = st.multiselect("Audience Intents", options=INTENT_OPTIONS, default=[])
        min_ease_to_enter = st.slider("Ease-to-enter >= ", min_value=0.0, max_value=1.0, value=0.0, step=0.05)

    topic_filter = None if selected_topic == "(all)" else selected_topic
    niches = _api_client.list_niches(
        {
            "topic": topic_filter,
            "lifecycle_stage": None if lifecycle_filter == "(all)" else lifecycle_filter,
            "intents": selected_intents,
            "min_ease_to_enter": min_ease_to_enter,
            "min_score": 0.0,
            "min_stability": 0.0,
            "max_competition": 1.0,
            "order_by": "score",
        }
    )
    if not niches:
        st.info("No niche data yet. Run discovery first.")
        return

    opportunity_map = compute_opportunity_scores(niches)

    enriched_niches: list[dict[str, Any]] = []
    keyword_cache: dict[int, list[dict[str, Any]]] = {}
    for row in niches:
        niche_id = int(row["id"])
        keywords = _api_client.list_keywords_for_niche(niche_id)
        keyword_cache[niche_id] = keywords
        avg_vpd = sum(float(k.get("avg_views_per_day", 0.0)) for k in keywords) / max(1, len(keywords))
        label = generate_insight_label(
            stability=float(row.get("stability_score", 0.0)),
            competition_score=float(row.get("competition_score", 0.0)),
            competition_index=float(row.get("competition_index", 1.0)),
            avg_views_per_day=avg_vpd,
        )
        row["insight_label"] = label
        row["opportunity_score"] = opportunity_map.get(niche_id, 0.0)
        enriched_niches.append(row)

    filtered: list[dict[str, Any]] = []
    for row in enriched_niches:
        niche_id = int(row["id"])
        keywords = keyword_cache[niche_id]
        if row["opportunity_score"] < min_opportunity:
            continue
        if only_low_competition and float(row.get("competition_score", 0.0)) < 0.67:
            continue
        if only_high_stability and float(row.get("stability_score", 0.0)) < 0.67:
            continue
        if only_small_niche and not is_small_niche(keywords, threshold=float(small_niche_threshold)):
            continue
        filtered.append(row)

    if not filtered:
        st.warning("No niches match current business filters.")
        return

    filtered_sorted = sorted(filtered, key=lambda x: float(x["opportunity_score"]), reverse=True)
    top_cards = filtered_sorted[: min(10, max(5, min(len(filtered_sorted), 10)))]
    _render_top_cards(top_cards, opportunity_map)
    _render_scatter(filtered_sorted, opportunity_map)

    st.subheader("Actionable Niche Decisions")
    for niche in filtered_sorted:
        niche_id = int(niche["id"])
        opportunity = float(niche["opportunity_score"])
        insight = str(niche["insight_label"])
        exp_title = (
            f"{insight} | {niche['name']} | Opportunity {opportunity:.1f}/10 | "
            f"Stability {float(niche.get('stability_score', 0.0)):.2f} | "
            f"Competition {float(niche.get('competition_index', 0.0)):.2f}"
        )
        with st.expander(exp_title, expanded=False):
            keywords = keyword_cache[niche_id]
            summary = summarize_niche(niche, keywords)

            c1, c2, c3, c4, c5 = st.columns(5)
            c1.metric("Opportunity", f"{opportunity:.1f}/10")
            c2.metric("Avg views/day", f"{summary['avg_views_per_day']}")
            c3.metric("Stability", f"{summary['stability_score']}")
            c4.metric("Competition", f"{summary['competition_score']}")
            c5.metric("Keywords", f"{summary['number_of_keywords']}")
            explain = _api_client.get_niche_explanation(niche_id)
            intents = niche.get("intents", [])
            ec1, ec2, ec3, ec4 = st.columns(4)
            ec1.metric("Lifecycle", str(explain.get("lifecycle_stage", "n/a")).upper())
            ec2.metric("Ease to Enter", f"{float(explain.get('ease_to_enter', 0.0)):.2f}")
            ec3.metric("Long-term", f"{float(explain.get('long_term_opportunity', 0.0)):.2f}")
            ec4.metric("Scalability", f"{float(explain.get('content_scalability', 0.0)):.2f}")
            if intents:
                st.caption(f"Audience intents: {', '.join(sorted({str(i) for i in intents}))}")
            st.progress(max(0.0, min(1.0, opportunity / 10.0)))
            st.markdown(f"**Best keyword:** `{summary['best_keyword']}`")
            st.info(str(summary["ai_explanation"]))
            if explain:
                st.markdown("**Why this niche scored this way**")
                st.write(f"- Why high: {explain.get('why_high', '')}")
                st.write(f"- Competition: {explain.get('competition_reason', '')}")
                st.write(f"- Opportunities: {explain.get('opportunities', '')}")

            action_col1, action_col2 = st.columns([1, 3])
            with action_col1:
                if st.button("Mark as GOLD NICHE", key=f"gold_{niche_id}", use_container_width=True):
                    _api_client.update_niche_status(niche_id, "gold")
                    st.success("Niche marked as GOLD.")
            with action_col2:
                st.caption("Decision hint: prioritize GREEN labels and Opportunity >= 7.0.")

            st.markdown("**Keyword patterns (grouped first):**")
            patterns = keyword_pattern_groups([str(row.get("keyword", "")) for row in keywords])
            st.dataframe(
                [{"pattern": name, "count": count} for name, count in patterns],
                use_container_width=True,
                hide_index=True,
            )

            st.markdown("**Keywords (expand each to inspect videos):**")
            for kw in keywords:
                kw_title = (
                    f"{kw['keyword']} | score {float(kw.get('score', 0.0)):.2f} | "
                    f"stability {float(kw.get('stability_score', 0.0)):.2f} | "
                    f"comp {float(kw.get('competition_index', 0.0)):.2f}"
                )
                with st.expander(kw_title, expanded=False):
                    videos = _api_client.list_videos_for_keyword(int(kw["id"]))
                    if not videos:
                        st.caption("No videos available for this keyword.")
                        continue
                    for video in videos:
                        col_a, col_b = st.columns([6, 1])
                        with col_a:
                            st.markdown(f"[{video['title']}]({video['url']})")
                            st.caption(
                                f"Channel: {video['channel_title']} | Views: {video['views']} | "
                                f"Published: {video['published_at']} | Days: {video['days_since_publish']} | "
                                f"Views/day: {float(video['views_per_day']):.2f}"
                            )
                        with col_b:
                            selected = st.checkbox(
                                "Select",
                                value=bool(video["selected"]),
                                key=f"video_{video['id']}",
                            )
                            if selected != bool(video["selected"]):
                                _api_client.set_video_selected(int(video["id"]), selected)
                                st.rerun()
