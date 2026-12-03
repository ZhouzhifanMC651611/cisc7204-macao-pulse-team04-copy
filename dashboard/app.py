"""Local presentation dashboard for the CISC7204 Macao Pulse project."""
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
from dash import Dash, Input, Output, dcc, html

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "processed"
PANEL = pd.read_csv(DATA / "quarterly_panel.csv")
VISITORS = pd.read_csv(DATA / "visitor_market_quarterly.csv")
QUARTERS = PANEL["quarter"].tolist()
LATEST = QUARTERS[-1].replace("Q", " Q")
TICK_QUARTERS = [q for q in QUARTERS[:-1] if q.endswith("Q1") and q[:4] != QUARTERS[-1][:4]]
TICK_QUARTERS.append(QUARTERS[-1])
BASELINES = {
    "mean": ("_index", "2019 quarterly average = 100"),
    "same": ("_same_quarter_index", "Matching 2019 quarter = 100"),
}
SERIES = (
    ("visitor_arrivals", "Visitor arrivals", "#075e8c", "solid", ",.0f", " visits"),
    ("hotel_occupancy_pct", "Hotel room occupancy", "#087f70", "dash", ".1f", "%"),
    ("retail_sales_mop_mn", "Nominal retail sales", "#a24d12", "dashdot", ",.0f", " MOP million"),
)
MARKETS = {
    "mainland_china": ("Chinese mainland", "#075e8c", "solid"),
    "hong_kong": ("Hong Kong SAR", "#087f70", "dash"),
    "taiwan": ("Taiwan region", "#6f4d91", "dot"),
    "south_korea": ("Republic of Korea", "#9a4b26", "dashdot"),
    "philippines": ("Philippines", "#306b30", "longdash"),
    "japan": ("Japan", "#a42454", "dash"),
    "usa": ("United States", "#4e5561", "longdashdot"),
}
DEFAULT_MARKETS = ["mainland_china", "japan"]
CONFIG = {"displayModeBar": False, "scrollZoom": False}


def chart(index_label, ymax):
    fig = go.Figure()
    fig.update_layout(
        template="plotly_white", autosize=True,
        margin=dict(l=44, r=16, t=12, b=64),
        paper_bgcolor="#ffffff", plot_bgcolor="#ffffff",
        font=dict(family="system-ui, sans-serif", size=12, color="#324b59"),
        hovermode="x unified", dragmode=False,
        legend=dict(orientation="h", x=0, y=-0.19, xanchor="left", yanchor="top", font_size=11),
    )
    fig.update_xaxes(
        type="category", categoryorder="array", categoryarray=QUARTERS,
        range=[-0.25, len(QUARTERS) - 0.75],
        tickmode="array", tickvals=TICK_QUARTERS, fixedrange=True, showgrid=False,
        ticktext=[q[:4] if q != QUARTERS[-1] else LATEST for q in TICK_QUARTERS],
        tickangle=0, tickfont_size=10, ticklabelstandoff=6,
    )
    fig.update_yaxes(
        range=[0, ymax], tick0=0, dtick=25, fixedrange=True,
        gridcolor="#e6edf0", zeroline=False, ticklabelstandoff=4,
    )
    fig.add_hline(y=100, line_color="#637d8b", line_dash="dot", line_width=1.25, layer="below")
    fig.update_layout(meta={"index_baseline": index_label})
    return fig


def add_line(fig, name, color, dash, values, raw_values, raw_format, raw_unit):
    fig.add_trace(go.Scatter(
        x=QUARTERS, y=values.tolist(), customdata=raw_values.tolist(),
        name=name, mode="lines", line=dict(color=color, dash=dash, width=2.5),
        hovertemplate=f"<b>%{{y:.1f}}</b> · %{{customdata:{raw_format}}}{raw_unit}<extra>{name}</extra>",
    ))


def summary_and_recovery(baseline):
    suffix, index_label = BASELINES[baseline]
    fig = chart(index_label, 130)
    cards = []
    for key, name, color, style, number_format, unit in SERIES:
        values = PANEL[f"{key}{suffix}"]
        add_line(fig, name, color, style, values, PANEL[key], number_format, unit)
        cards.append(html.Div([
            html.Div(name, className="metric-label"),
            html.Div(f"{values.iloc[-1]:.1f}", className="metric-number", style={"color": color}),
            html.Div(f"{PANEL[key].iloc[-1]:{number_format}}{unit}", className="metric-raw"),
        ], className="metric"))
    return cards, fig, index_label


def market_recovery(selected):
    fig = chart(BASELINES["same"][1], 150)
    if not selected:
        fig.add_annotation(text="Select a source market to compare recovery.", showarrow=False,
                           x=0.5, y=0.48, xref="paper", yref="paper", font_size=13)
    for key in selected or []:
        name, color, style = MARKETS[key]
        add_line(fig, name, color, style, VISITORS[f"{key}_same_quarter_index"],
                 VISITORS[key], ",.0f", " visits")
    return fig


app = Dash(__name__, title="Macao Pulse | CISC7204", update_title=None)
initial_cards, initial_recovery, initial_label = summary_and_recovery("mean")
app.layout = html.Main([
    html.Header([
        html.P("CISC7204  /  TEAM 04", className="eyebrow"),
        html.H1("Macao Pulse"),
        html.P("Tourism, hotel occupancy and retail recovery", className="deck"),
        html.Div(f"{QUARTERS[0].replace('Q', ' Q')} – {LATEST}", className="period"),
    ], className="masthead"),
    html.Section([
        html.Div([
            html.H2(f"{LATEST} at a glance"),
            html.P(initial_label, id="snapshot-baseline", className="muted", **{"aria-live": "polite"}),
        ], className="snapshot-heading"),
        html.Div(initial_cards, id="snapshot-cards", className="metrics"),
    ], className="snapshot", **{"aria-label": "Latest quarter summary"}),
    html.Div([
        html.Section([
            html.P("01  /  THREE INDICATORS", className="eyebrow"),
            html.H2("The recovery curves"),
            html.Fieldset([
                html.Legend("Index baseline"),
                dcc.RadioItems(
                    id="recovery-baseline",
                    options=[{"label": "2019 quarterly average", "value": "mean"},
                             {"label": "Matching 2019 quarter", "value": "same"}],
                    value="mean", inline=True, className="baseline",
                ),
            ], className="control"),
            dcc.Graph(id="recovery-chart", figure=initial_recovery, config=CONFIG, className="chart"),
        ], className="card"),
        html.Section([
            html.P("02  /  VISITOR MARKETS", className="eyebrow"),
            html.H2("Recovery by source market"),
            html.Div([
                html.Div("Source markets", className="control-label", id="market-label"),
                dcc.Dropdown(id="market-select", options=[
                    {"label": label, "value": key} for key, (label, _, _) in MARKETS.items()
                ], value=DEFAULT_MARKETS, multi=True, placeholder="Select source markets"),
            ], className="control", **{"role": "group", "aria-labelledby": "market-label"}),
            dcc.Graph(id="market-chart", figure=market_recovery(DEFAULT_MARKETS),
                      config=CONFIG, className="chart"),
        ], className="card"),
    ], className="charts"),
    html.Footer([
        html.P(["The dotted line marks 100. The visitor-market chart uses the matching quarter in 2019. "
                "Markets are classified by place of travel-document issue."]),
        html.P(["Data from Macao DSEC · ",
                html.A("Visitor arrivals", href="https://www.dsec.gov.mo/en-US/Statistic?id=402"),
                " · ", html.A("Hotel occupancy", href="https://www.dsec.gov.mo/en-US/Statistic?id=403"),
                " · ", html.A("Retail trade", href="https://www.dsec.gov.mo/en-US/Statistic?id=504")]),
    ], className="footnote"),
], className="page")


@app.callback(
    Output("snapshot-cards", "children"),
    Output("recovery-chart", "figure"),
    Output("snapshot-baseline", "children"),
    Input("recovery-baseline", "value"),
)
def update_baseline(baseline):
    return summary_and_recovery(baseline)


@app.callback(Output("market-chart", "figure"), Input("market-select", "value"))
def update_markets(selected):
    return market_recovery(selected)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8050)
