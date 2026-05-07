from __future__ import annotations

from typing import Any

import streamlit as st

from src.presentation.streamlit.components.theme import lifecycle_color, risk_color


def render_ai_insight_cards(rows: list[dict[str, Any]]) -> None:
    if not rows:
        st.info("No market insights available yet.")
        return
    best = max(rows, key=lambda item: float(item.get("final_score", 0.0)))
    emerging = [row for row in rows if str(row.get("lifecycle_stage", "")).lower() in {"emerging", "growing"}]
    fastest = max(emerging or rows, key=lambda item: float(item.get("long_term_opportunity", 0.0)))
    low_comp = min(rows, key=lambda item: float(item.get("competition_index", 1.0)))

    cards = [
        ("Best niche to enter now", best, "Strong balance of ease, growth, and scalability."),
        ("Best evergreen opportunity", fastest, "High long-term persistence and lifecycle momentum."),
        ("Fast growth opportunity", low_comp, "Lower competition pressure with room for rapid entry."),
    ]
    cols = st.columns(3)
    for col, (title, niche, desc) in zip(cols, cards):
        with col:
            st.markdown(
                f"""
<div style="padding:14px;border-radius:12px;border:1px solid #bfdbfe;background:#eff6ff;">
  <div style="font-size:12px;color:#1d4ed8;">{title}</div>
  <div style="font-size:18px;font-weight:700;">{niche.get("name", "-")}</div>
  <div style="font-size:12px;color:#334155;margin-top:6px;">{desc}</div>
</div>
""",
                unsafe_allow_html=True,
            )


def render_explainability_panel(row: dict[str, Any]) -> None:
    st.markdown("### Explainability")
    st.write(f"**Why this niche is good:** {row.get('why_high', 'No explanation yet')}")
    st.write(f"**Why this niche is risky:** {row.get('competition_reason', 'No risk summary yet')}")
    st.write(
        f"**Estimated difficulty:** "
        f"{'Easy' if float(row.get('ease_to_enter', 0.0)) >= 0.67 else ('Medium' if float(row.get('ease_to_enter', 0.0)) >= 0.4 else 'Hard')}"
    )
    st.write(
        f"**Estimated monetization:** "
        f"{'High' if float(row.get('long_term_opportunity', 0.0)) >= 0.67 else ('Moderate' if float(row.get('long_term_opportunity', 0.0)) >= 0.4 else 'Low')}"
    )
    st.info(str(row.get("opportunities", "No specific opportunity recommendation yet.")))


def render_executive_summary(rows: list[dict[str, Any]]) -> None:
    if not rows:
        st.info("No data available to build executive summary.")
        return
    total = len(rows)
    best = max(rows, key=lambda item: float(item.get("final_score", 0.0)))
    avg_final = sum(float(item.get("final_score", 0.0)) for item in rows) / max(1, total)
    emerging = len([item for item in rows if str(item.get("lifecycle_stage", "")).lower() in {"emerging", "growing"}])
    low_risk = len([item for item in rows if float(item.get("competition_index", 1.0)) <= 0.45])
    lifecycle = str(best.get("lifecycle_stage", "unknown")).lower()
    life_color = lifecycle_color(lifecycle)
    risk = float(best.get("competition_index", 1.0))
    risk_hex = risk_color(risk)
    text = (
        f"Market scan covers {total} filtered niches with average final score {avg_final:.2f}. "
        f"{emerging} niches show emerging/growing momentum and {low_risk} are in low-competition zone. "
        f"Current top strategic niche is '{best.get('name', '-')}' ({lifecycle.upper()}) "
        f"with final score {float(best.get('final_score', 0.0)):.2f}."
    )
    st.markdown(
        f"""
<div style="padding:16px;border-radius:14px;border:1px solid #cbd5e1;background:linear-gradient(90deg,#f8fafc,#eef2ff);">
  <div style="display:flex;justify-content:space-between;align-items:center;">
    <div style="font-size:14px;font-weight:700;color:#1e293b;">AI Executive Summary</div>
    <div style="font-size:12px;color:{life_color};font-weight:700;">Top lifecycle: {lifecycle.upper()}</div>
  </div>
  <div style="font-size:14px;color:#334155;margin-top:8px;line-height:1.5;">{text}</div>
  <div style="font-size:12px;margin-top:8px;color:{risk_hex};">Risk signal on top niche (competition index): {risk:.2f}</div>
</div>
""",
        unsafe_allow_html=True,
    )


def render_semantic_legend() -> None:
    st.markdown(
        """
<div style="padding:12px;border-radius:10px;border:1px solid #cbd5e1;background:#f8fafc;margin-bottom:8px;">
  <div style="font-size:13px;font-weight:700;color:#1e293b;margin-bottom:6px;">Semantic Legend</div>
  <div style="display:flex;gap:14px;flex-wrap:wrap;font-size:12px;">
    <span><span style="display:inline-block;width:10px;height:10px;background:#3b82f6;border-radius:50%;margin-right:6px;"></span>Emerging</span>
    <span><span style="display:inline-block;width:10px;height:10px;background:#14b8a6;border-radius:50%;margin-right:6px;"></span>Growing</span>
    <span><span style="display:inline-block;width:10px;height:10px;background:#22c55e;border-radius:50%;margin-right:6px;"></span>Stable</span>
    <span><span style="display:inline-block;width:10px;height:10px;background:#f59e0b;border-radius:50%;margin-right:6px;"></span>Saturated</span>
    <span><span style="display:inline-block;width:10px;height:10px;background:#ef4444;border-radius:50%;margin-right:6px;"></span>Declining</span>
  </div>
  <div style="margin-top:6px;font-size:12px;">
    Risk by competition index:
    <span style="color:#22c55e;font-weight:700;">Low (<=0.35)</span> |
    <span style="color:#f59e0b;font-weight:700;">Medium (0.35-0.65)</span> |
    <span style="color:#ef4444;font-weight:700;">High (>0.65)</span>
  </div>
</div>
""",
        unsafe_allow_html=True,
    )
