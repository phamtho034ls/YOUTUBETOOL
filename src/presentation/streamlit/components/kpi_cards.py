from __future__ import annotations

import streamlit as st


def render_kpi_cards(kpis: list[tuple[str, str, str]]) -> None:
    if not kpis:
        return
    cols = st.columns(len(kpis))
    for col, (title, value, caption) in zip(cols, kpis):
        with col:
            st.markdown(
                f"""
<div style="padding:12px;border-radius:12px;border:1px solid #d1d5db;background:#11182708;">
  <div style="font-size:12px;color:#6b7280;">{title}</div>
  <div style="font-size:26px;font-weight:700;line-height:1.2;">{value}</div>
  <div style="font-size:12px;color:#6b7280;">{caption}</div>
</div>
""",
                unsafe_allow_html=True,
            )
