from __future__ import annotations

from typing import Any

import streamlit as st

from src.presentation.streamlit.components.theme import lifecycle_color, risk_color


def render_recommendation_strip(recommendations: list[dict[str, Any]]) -> None:
    cols = st.columns(max(1, len(recommendations)))
    for idx, item in enumerate(recommendations):
        with cols[idx]:
            st.markdown(
                f"""
<div style="padding:14px;border-radius:12px;border:1px solid #a7f3d0;background:#ecfeff;">
  <div style="font-size:12px;color:#0f766e;">{item.get("label", "")}</div>
  <div style="font-size:18px;font-weight:700;">{item.get("name", "-")}</div>
  <div style="font-size:12px;color:#334155;margin-top:6px;">{item.get("reason", "")}</div>
</div>
""",
                unsafe_allow_html=True,
            )


def render_opportunity_card(row: dict[str, Any], key_prefix: str = "opp") -> bool:
    lifecycle = str(row.get("lifecycle_stage", "unknown")).lower()
    lifecycle_hex = lifecycle_color(lifecycle)
    risk_hex = risk_color(float(row.get("competition_index", 1.0)))
    st.markdown(
        f"""
<div style="padding:14px;border-radius:12px;border:1px solid #d1d5db;background:#ffffff;">
  <div style="font-size:12px;color:{lifecycle_hex};font-weight:700;">{str(row.get("lifecycle_stage", "unknown")).upper()}</div>
  <div style="font-size:18px;font-weight:700;">{row.get("name", "-")}</div>
  <div style="font-size:13px;margin-top:6px;">Final score: <b>{float(row.get("final_score", 0.0)):.2f}</b></div>
  <div style="font-size:13px;">Ease to enter: <b>{float(row.get("ease_to_enter", 0.0)):.2f}</b></div>
  <div style="font-size:13px;">Long-term: <b>{float(row.get("long_term_opportunity", 0.0)):.2f}</b></div>
  <div style="font-size:13px;">Scalability: <b>{float(row.get("content_scalability", 0.0)):.2f}</b></div>
  <div style="font-size:12px;margin-top:6px;color:{risk_hex};">Risk signal by competition: {float(row.get("competition_index", 0.0)):.2f}</div>
</div>
""",
        unsafe_allow_html=True,
    )
    return st.button("Open Deep Dive", key=f"{key_prefix}_open_{row.get('id')}", use_container_width=True)
