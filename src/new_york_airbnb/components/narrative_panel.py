"""Clear, natural Portuguese (PT-BR) statistical narrative panel."""

from __future__ import annotations

from dash import html

from new_york_airbnb.data.statistics import GlobalSummary


def build_narrative_panel(summary: GlobalSummary) -> html.Div:
    """Create readable insight cards explaining the main patterns in NYC Airbnb data."""
    return html.Div(
        className="ny-narrative-grid",
        children=[
            html.Div(
                className="ny-narrative-card",
                children=[
                    html.H4(
                        "1. Por que olhamos para a mediana?",
                        className="ny-narrative-title",
                    ),
                    html.P(
                        f"A maioria das diárias fica entre ${summary.q1_price:.0f} e "
                        f"${summary.q3_price:.0f} (mediana de ${summary.median_price:.0f}). "
                        f"Porém, imóveis de luxo passam de ${summary.p99_price:.0f} e puxam "
                        "a média para cima. A mediana mostra melhor o valor típico.",
                        className="ny-narrative-body",
                    ),
                ],
            ),
            html.Div(
                className="ny-narrative-card",
                children=[
                    html.H4(
                        "2. O efeito da Lei Local 18 (30+ noites)",
                        className="ny-narrative-title",
                    ),
                    html.P(
                        f"Como Nova York restringiu aluguéis curtos sem registro, "
                        f"{summary.pct_long_term:.1f}% dos anúncios passaram a exigir pelo "
                        "menos 30 noites. Isso dividiu a cidade entre aluguéis mensais e "
                        "quartos ou hotéis para estadias curtas.".replace(".", ","),
                        className="ny-narrative-body",
                    ),
                ],
            ),
            html.Div(
                className="ny-narrative-card",
                children=[
                    html.H4(
                        "3. Onde estão os imóveis e quanto custam",
                        className="ny-narrative-title",
                    ),
                    html.P(
                        "Manhattan e Brooklyn concentram cerca de 76% de toda a oferta. "
                        "Alugar um imóvel inteiro custa bem mais caro do que um quarto "
                        "privativo em todos os cinco distritos da cidade.",
                        className="ny-narrative-body",
                    ),
                ],
            ),
            html.Div(
                className="ny-narrative-card",
                children=[
                    html.H4(
                        "4. Disponibilidade e bairros mais populares",
                        className="ny-narrative-title",
                    ),
                    html.P(
                        "Muitos imóveis ficam abertos quase o ano inteiro (300+ dias), "
                        "enquanto outros só abrem em datas pontuais. Williamsburg, "
                        "Bedford-Stuyvesant e Midtown lideram em quantidade de anúncios.",
                        className="ny-narrative-body",
                    ),
                ],
            ),
        ],
    )
