"""Paleta de cores inspirada na Plataforma Nilo Peçanha e tema Plotly padronizado."""

from __future__ import annotations

import plotly.graph_objects as go

PNP_COLORS = {
    "primary_blue": "#155BCB",
    "dark_blue": "#0E449E",
    "light_blue_bg": "#EDF5FF",
    "border_blue": "#CFE2FF",
    "panel_gray": "#F4F6FA",
    "coral_red": "#D9483B",
    "amber": "#D97706",
    "slate_ref": "#475569",
    "text_dark": "#1E293B",
    "text_muted": "#64748B",
    "grid": "#E2E8F0",
    "white": "#FFFFFF",
}


def apply_pnp_theme(
    fig: go.Figure,
    title: str,
    subtitle: str = "",
    height: int = 420,
    top_margin: int | None = None,
) -> go.Figure:
    """Aplica o layout visual unificado do painel a uma figura Plotly."""
    full_title = (
        f"<b>{title}</b><br>"
        f"<span style='font-size:12px;color:{PNP_COLORS['text_muted']}'>{subtitle}</span>"
        if subtitle
        else f"<b>{title}</b>"
    )
    resolved_top = top_margin if top_margin is not None else (115 if subtitle else 75)
    fig.update_layout(
        title={
            "text": full_title,
            "x": 0.0,
            "xanchor": "left",
            "y": 0.97,
            "yref": "container",
            "yanchor": "top",
            "pad": {"b": 16},
            "font": {"size": 16, "color": PNP_COLORS["text_dark"]},
        },
        height=height,
        paper_bgcolor=PNP_COLORS["white"],
        plot_bgcolor=PNP_COLORS["white"],
        font={"family": "sans-serif", "color": PNP_COLORS["text_dark"], "size": 12},
        margin={"l": 20, "r": 24, "t": resolved_top, "b": 48},
        hoverlabel={
            "bgcolor": PNP_COLORS["white"],
            "bordercolor": PNP_COLORS["primary_blue"],
            "font": {"color": PNP_COLORS["text_dark"], "size": 12},
        },
        legend={
            "orientation": "h",
            "yanchor": "bottom",
            "y": 1.03,
            "xanchor": "left",
            "x": 0.0,
        },
    )
    fig.update_xaxes(
        showgrid=False,
        linecolor=PNP_COLORS["grid"],
        tickfont={"color": PNP_COLORS["text_muted"]},
    )
    fig.update_yaxes(
        gridcolor=PNP_COLORS["grid"],
        zeroline=False,
        tickfont={"color": PNP_COLORS["text_muted"]},
    )
    return fig
