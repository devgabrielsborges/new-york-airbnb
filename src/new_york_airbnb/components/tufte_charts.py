"""Six Tufte-inspired statistical visualizations with high data-to-ink ratio."""

from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from new_york_airbnb.data.statistics import compute_borough_summaries


def _apply_tufte_layout(fig: go.Figure, title: str, subtitle: str) -> go.Figure:
    """Apply shared Edward Tufte styling: minimal ink, no chartjunk, clean typography."""
    fig.update_layout(
        title=dict(
            text=f"<b>{title}</b><br><span style='font-size:12px;color:#717171'>{subtitle}</span>",
            x=0.0,
            xanchor="left",
            y=0.97,
            yanchor="top",
            yref="container",
            font=dict(family="Inter, sans-serif", size=15, color="#222222"),
        ),
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, sans-serif", size=12, color="#222222"),
        margin=dict(l=54, r=24, t=72, b=42),
        showlegend=False,
    )
    fig.update_xaxes(
        showgrid=False,
        linecolor="#CCCCCC",
        ticks="outside",
        tickcolor="#CCCCCC",
        automargin=True,
    )
    fig.update_yaxes(
        showgrid=False,
        linecolor="#CCCCCC",
        ticks="outside",
        tickcolor="#CCCCCC",
        automargin=True,
    )
    return fig


def build_price_distribution_figure(df: pd.DataFrame) -> go.Figure:
    """1. Minimalist boxplot + histogram showing linear price distribution up to P99 ($999)."""
    subset = df.loc[df["price"] <= 999.0]
    prices = subset["price"].to_numpy(dtype=float)
    q1, med, q3 = np.percentile(prices, [25.0, 50.0, 75.0]) if len(prices) > 0 else (0.0, 0.0, 0.0)

    fig = make_subplots(
        rows=2,
        cols=1,
        shared_xaxes=True,
        row_heights=[0.28, 0.72],
        vertical_spacing=0.04,
    )

    fig.add_trace(
        go.Box(
            x=prices,
            name="Preços",
            orientation="h",
            marker=dict(color="#00204C", size=3, opacity=0.45),
            line=dict(color="#222222", width=1.5),
            fillcolor="rgba(0, 32, 76, 0.12)",
            boxpoints="outliers",
        ),
        row=1,
        col=1,
    )

    fig.add_trace(
        go.Histogram(
            x=prices,
            nbinsx=45,
            marker=dict(color="#00204C", line=dict(color="#FFFFFF", width=0.8)),
            opacity=0.85,
            name="Frequência",
        ),
        row=2,
        col=1,
    )

    fig.add_vline(x=med, line_dash="dot", line_color="#FF385C", line_width=1.5, row=2, col=1)
    fig.add_annotation(
        x=med,
        y=1.0,
        yref="y2 domain",
        text=f"Mediana: ${med:.0f} (IQR: ${q1:.0f}–${q3:.0f})",
        showarrow=False,
        xanchor="left",
        xshift=6,
        font=dict(size=11, color="#FF385C"),
    )

    fig.update_yaxes(rangemode="tozero", row=2, col=1)
    fig.update_yaxes(showticklabels=False, ticks="", linecolor="rgba(0,0,0,0)", row=1, col=1)
    fig.update_xaxes(title_text="Diária em USD", row=2, col=1)

    _apply_tufte_layout(
        fig,
        "1. Distribuição dos preços por noite",
        "A maioria custa abaixo de $200, com poucos imóveis muito caros",
    )
    return fig


def build_borough_dotplot_figure(df: pd.DataFrame) -> go.Figure:
    """2. Ordered Cleveland dot plot with IQR range bars across NYC boroughs."""
    summaries = compute_borough_summaries(df)
    boroughs = [s.neighbourhood_group for s in reversed(summaries)]
    medians = [s.median_price for s in reversed(summaries)]
    q1s = [s.q1_price for s in reversed(summaries)]
    q3s = [s.q3_price for s in reversed(summaries)]

    fig = go.Figure()
    for b, q1, q3 in zip(boroughs, q1s, q3s, strict=True):
        fig.add_trace(
            go.Scatter(
                x=[q1, q3],
                y=[b, b],
                mode="lines",
                line=dict(color="#B0B0B0", width=3),
                hoverinfo="skip",
            )
        )

    fig.add_trace(
        go.Scatter(
            x=medians,
            y=boroughs,
            mode="markers+text",
            marker=dict(color="#FF385C", size=11),
            text=[f"${m:.0f}" for m in medians],
            textposition="top center",
            textfont=dict(size=11, color="#222222"),
            hovertemplate="<b>%{y}</b><br>Mediana: $%{x:.0f}<extra></extra>",
        )
    )

    fig.update_xaxes(title_text="Diária Mediana e Intervalo Interquartil (USD)", rangemode="tozero")
    _apply_tufte_layout(
        fig,
        "2. Preço típico por distrito",
        "Ponto vermelho mostra a mediana; a barra cinza mostra a faixa central (25% a 75%)",
    )
    fig.update_layout(margin=dict(l=110, r=32, t=82, b=46))
    return fig


def build_room_type_by_borough_figure(df: pd.DataFrame) -> go.Figure:
    """3. Dumbbell chart comparing median prices: Entire home/apt vs Private room per borough."""
    summaries = compute_borough_summaries(df)
    boroughs = [s.neighbourhood_group for s in reversed(summaries)]

    entire_meds: list[float | None] = []
    private_meds: list[float | None] = []

    fig = go.Figure()
    for b in boroughs:
        sub = df.loc[df["neighbourhood_group"] == b]
        e_prices = sub.loc[sub["room_type"] == "Entire home/apt", "price"]
        p_prices = sub.loc[sub["room_type"] == "Private room", "price"]
        e_val = float(e_prices.median()) if not e_prices.empty else None
        p_val = float(p_prices.median()) if not p_prices.empty else None
        entire_meds.append(e_val)
        private_meds.append(p_val)
        if e_val is not None and p_val is not None:
            fig.add_trace(
                go.Scatter(
                    x=[p_val, e_val],
                    y=[b, b],
                    mode="lines",
                    line=dict(color="#CCCCCC", width=2.5),
                    hoverinfo="skip",
                    showlegend=False,
                )
            )

    fig.add_trace(
        go.Scatter(
            x=private_meds,
            y=boroughs,
            mode="markers+text",
            name="Quarto privativo",
            marker=dict(color="#00204C", size=10),
            text=[f"${v:.0f} " if v is not None else "" for v in private_meds],
            textposition="middle left",
            textfont=dict(size=10, color="#00204C"),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=entire_meds,
            y=boroughs,
            mode="markers+text",
            name="Imóvel inteiro",
            marker=dict(color="#FF385C", size=10),
            text=[f" ${v:.0f}" if v is not None else "" for v in entire_meds],
            textposition="middle right",
            textfont=dict(size=10, color="#FF385C"),
        )
    )

    fig.update_xaxes(title_text="Diária Mediana (USD)", rangemode="tozero")
    _apply_tufte_layout(
        fig,
        "3. Imóvel inteiro vs. Quarto privativo",
        "Diferença no preço mediano dentro de cada distrito",
    )
    fig.update_layout(
        showlegend=True,
        margin=dict(l=54, r=24, t=110, b=42),
        legend=dict(orientation="h", y=1.01, yanchor="bottom", x=0.0, xanchor="left"),
    )
    return fig


def build_ll18_regime_share_figure(df: pd.DataFrame) -> go.Figure:
    """4. Zero-baseline 100% stacked horizontal bars showing Local Law 18 share per borough."""
    summaries = compute_borough_summaries(df)
    boroughs = [s.neighbourhood_group for s in reversed(summaries)]

    long_pcts: list[float] = []
    short_pcts: list[float] = []
    for b in boroughs:
        sub = df.loc[df["neighbourhood_group"] == b]
        pct_long = float((sub["minimum_nights"] >= 30).mean() * 100.0) if not sub.empty else 0.0
        long_pcts.append(round(pct_long, 1))
        short_pcts.append(round(100.0 - pct_long, 1))

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            y=boroughs,
            x=long_pcts,
            name="Longa Estadia (≥30d · LL18)",
            orientation="h",
            marker=dict(color="#00204C"),
            text=[f"{v:.1f}%" for v in long_pcts],
            textposition="inside",
            insidetextanchor="middle",
        )
    )
    fig.add_trace(
        go.Bar(
            y=boroughs,
            x=short_pcts,
            name="Curta Estadia (<30d)",
            orientation="h",
            marker=dict(color="#E0E0E0"),
            text=[f"{v:.1f}%" for v in short_pcts],
            textposition="inside",
            insidetextanchor="middle",
            textfont=dict(color="#222222"),
        )
    )

    fig.update_layout(barmode="stack")
    fig.update_xaxes(title_text="Proporção da Oferta (%)", range=[0, 100], rangemode="tozero")
    _apply_tufte_layout(
        fig,
        "4. Estadias curtas vs. longas (30+ noites)",
        "Participação de imóveis com mínimo de 30 noites em cada distrito",
    )
    fig.update_layout(
        showlegend=True,
        margin=dict(l=54, r=24, t=110, b=42),
        legend=dict(orientation="h", y=1.01, yanchor="bottom", x=0.0, xanchor="left"),
    )
    return fig


def build_availability_bimodal_figure(df: pd.DataFrame) -> go.Figure:
    """5. Minimalist comparative boxplot of annual availability (days/year) by stay regime."""
    short_avail = df.loc[df["minimum_nights"] < 30, "availability_365"].to_numpy(dtype=float)
    long_avail = df.loc[df["minimum_nights"] >= 30, "availability_365"].to_numpy(dtype=float)

    def _stats(arr: np.ndarray) -> tuple[float, float, float, float]:
        if len(arr) == 0:
            return (0.0, 0.0, 0.0, 0.0)
        q1, med, q3 = np.percentile(arr, [25.0, 50.0, 75.0])
        return (float(q1), float(med), float(q3), float(np.mean(arr)))

    s_q1, s_med, s_q3, s_mean = _stats(short_avail)
    l_q1, l_med, l_q3, l_mean = _stats(long_avail)

    fig = go.Figure()
    fig.add_trace(
        go.Box(
            x=short_avail,
            name="Curta (<30d)",
            orientation="h",
            marker=dict(color="#717171", size=3),
            line=dict(color="#484848", width=1.5),
            fillcolor="rgba(113, 113, 113, 0.15)",
            boxmean=True,
            hoverinfo="skip",
        )
    )
    fig.add_trace(
        go.Box(
            x=long_avail,
            name="Longa (≥30d)",
            orientation="h",
            marker=dict(color="#FF385C", size=3),
            line=dict(color="#FF385C", width=1.5),
            fillcolor="rgba(255, 56, 92, 0.15)",
            boxmean=True,
            hoverinfo="skip",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=[s_med, l_med],
            y=["Curta (<30d)", "Longa (≥30d)"],
            mode="markers",
            marker=dict(color=["#484848", "#FF385C"], size=9),
            customdata=[[s_q1, s_q3, s_mean], [l_q1, l_q3, l_mean]],
            hovertemplate=(
                "<b>%{y}</b><br>"
                "Mediana: <b>%{x:.0f} dias</b><br>"
                "IQR (25%–75%): %{customdata[0]:.0f}–%{customdata[1]:.0f} dias<br>"
                "Média: %{customdata[2]:.0f} dias"
                "<extra></extra>"
            ),
        )
    )

    fig.add_annotation(
        x=s_med,
        y="Curta (<30d)",
        text=f"Mediana: {s_med:.0f}d",
        showarrow=False,
        yshift=30,
        font=dict(size=11, color="#484848"),
    )
    fig.add_annotation(
        x=l_med,
        y="Longa (≥30d)",
        text=f"Mediana: {l_med:.0f}d",
        showarrow=False,
        yshift=30,
        font=dict(size=11, color="#FF385C"),
    )

    fig.update_xaxes(
        title_text="Disponibilidade Anual (dias / ano)",
        range=[-15, 385],
        tickvals=[0, 90, 180, 270, 365],
        rangemode="tozero",
    )
    _apply_tufte_layout(
        fig,
        "5. Quantos dias por ano ficam disponíveis?",
        "Comparação de dias disponíveis entre estadias curtas e longas",
    )
    fig.update_layout(boxgap=0.55, margin=dict(l=110, r=36, t=96, b=48))
    return fig


def build_top_neighbourhoods_figure(df: pd.DataFrame, top_n: int = 12) -> go.Figure:
    """6. Ordered Lollipop chart of the top N neighborhoods by volume colored by median price."""
    grouped = (
        df.groupby("neighbourhood", as_index=False)
        .agg(count=("id", "count"), median_price=("price", "median"))
        .sort_values("count", ascending=False)
        .head(top_n)
        .sort_values("count", ascending=True)
    )

    hoods = grouped["neighbourhood"].tolist()
    counts = grouped["count"].tolist()
    meds = grouped["median_price"].tolist()

    fig = go.Figure()
    for h, c in zip(hoods, counts, strict=True):
        fig.add_trace(
            go.Scatter(
                x=[0, c],
                y=[h, h],
                mode="lines",
                line=dict(color="#D0D0D0", width=2),
                hoverinfo="skip",
            )
        )

    fig.add_trace(
        go.Scatter(
            x=counts,
            y=hoods,
            mode="markers+text",
            marker=dict(
                size=10,
                color=meds,
                colorscale="Cividis",
                showscale=True,
                colorbar=dict(title=dict(text="Mediana $", font=dict(size=10)), thickness=10),
            ),
            text=[f" {c} (${m:.0f})" for c, m in zip(counts, meds, strict=True)],
            textposition="middle right",
            textfont=dict(size=10, color="#222222"),
            hovertemplate="<b>%{y}</b><br>Anúncios: %{x}<extra></extra>",
        )
    )

    max_count = max(counts) if counts else 100
    fig.update_xaxes(
        title_text="Quantidade de anúncios (com preço mediano)",
        range=[0, max_count * 1.28],
        rangemode="tozero",
    )
    _apply_tufte_layout(
        fig,
        f"6. Os {top_n} bairros com mais anúncios",
        "Quantidade de imóveis e diária mediana em cada bairro",
    )
    return fig
