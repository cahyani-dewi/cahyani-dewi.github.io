# CC8 / Menu prices challenge - "London charges extra for the sausage roll, not the latte"
# Run in Google Colab. Upload menu_iconic_by_year_region.csv (week08 data folder) first.
# Output: chart1_london_premium.html and chart2_sausage_vs_latte.html for your GitHub Pages site.

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

INK, INK2, GRID, BASE = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
BLUE, GREY, ORANGE = "#257de0", "#a8a8a8", "#f47230"
SOURCE = ("Source: LSE Growth Lab, AutoCPI (menu photos). Median menu prices, nominal £. "
          "UK = all 25 city regions in the data, including London.")
YEAR = 2025                                   # latest complete year (2026 only runs to August)
COFFEE = {"latte", "cappuccino", "flat white"}

d = pd.read_csv("menu_iconic_by_year_region.csv")   # item, year, itl1_id, itl1, prices, median_price
d = d[d["item"] != "english breakfast"]              # mixes tea (~£2) and the full breakfast meal


def style(fig, title, subtitle, height=520):
    fig.update_layout(
        title=dict(text=f"<b>{title}</b><br><span style='font-size:13px;color:{INK2}'>{subtitle}</span>",
                   x=0.01, xanchor="left", font=dict(size=19, color=INK)),
        font=dict(family="Arial, sans-serif", size=13, color=INK2),
        plot_bgcolor="white", paper_bgcolor="white", height=height,
        margin=dict(l=40, r=40, t=110, b=70), hoverlabel=dict(bgcolor="white", font_color=INK),
    )
    fig.add_annotation(text=SOURCE, x=0, y=-0.14, xref="paper", yref="paper", showarrow=False,
                       xanchor="left", font=dict(size=10, color=INK2))
    return fig


# ---------- Chart 1: London premium over the UK median, by item ----------
w = d[d["year"] == YEAR].pivot_table(index="item", columns="itl1_id", values="median_price")
n = d[(d["year"] == YEAR) & (d["itl1_id"] == "TLI")].set_index("item")["prices"]
p = pd.DataFrame({"london": w["TLI"], "uk": w["UK"], "n": n})
p["prem"] = (p["london"] / p["uk"] - 1) * 100
p = p.sort_values("prem")
p["name"] = [i.capitalize() for i in p.index]
print(p.round(2))                             # check: sausage roll ≈ +33%, latte ≈ +1%

fig1 = go.Figure()
for is_coffee, col, label in [(False, BLUE, "Food & beer"), (True, GREY, "Coffee")]:
    q = p[p.index.isin(COFFEE) == is_coffee]
    fig1.add_trace(go.Bar(
        x=q["prem"], y=q["name"], orientation="h", marker_color=col, name=label,
        text=[(f"{v:+.0f}%" if round(v) else "0%") + f"  (£{l:.2f} vs £{u:.2f})"
              for v, l, u in zip(q["prem"], q["london"], q["uk"])],
        textposition="outside", textfont=dict(color=INK, size=12), cliponaxis=False,
        customdata=q[["london", "uk", "n"]].values,
        hovertemplate="<b>%{y}</b><br>London £%{customdata[0]:.2f} vs UK £%{customdata[1]:.2f}"
                      "<br>Premium %{x:+.1f}%<br>%{customdata[2]:,} London prices<extra></extra>",
    ))
fig1.update_yaxes(categoryorder="array", categoryarray=list(p["name"]), showgrid=False)
fig1.update_xaxes(range=[-2, 50], ticksuffix="%", gridcolor=GRID, zeroline=True, zerolinecolor=BASE)
fig1.update_layout(barmode="overlay", legend=dict(x=0.75, y=0.08, bgcolor="rgba(0,0,0,0)"))
style(fig1, "In London, a sausage roll costs a third more. A latte costs 1% more.",
      f"London median price vs UK median, {YEAR}")
fig1.show()
fig1.write_html("chart1_london_premium.html", include_plotlyjs="cdn")

# ---------- Chart 2: London vs UK over time, sausage roll and latte ----------
items = ["sausage roll", "latte"]
fig2 = make_subplots(rows=1, cols=2, subplot_titles=[f"<b>{i.capitalize()}</b>" for i in items],
                     horizontal_spacing=0.12)
for k, item in enumerate(items, start=1):
    t = (d[(d["item"] == item) & (d["year"] <= YEAR)]
         .pivot_table(index="year", columns="itl1_id", values="median_price"))
    # shaded gap = London premium
    fig2.add_trace(go.Scatter(x=t.index, y=t["UK"], mode="lines", line=dict(color=BLUE, width=0),
                              showlegend=False, hoverinfo="skip"), row=1, col=k)
    fig2.add_trace(go.Scatter(x=t.index, y=t["TLI"], mode="lines", line=dict(color=BLUE, width=0),
                              fill="tonexty", fillcolor="rgba(244,114,48,0.15)",
                              showlegend=False, hoverinfo="skip"), row=1, col=k)
    for col_id, name, col in [("TLI", "London", ORANGE), ("UK", "UK", BLUE)]:
        fig2.add_trace(go.Scatter(
            x=t.index, y=t[col_id], mode="lines+markers", name=name, legendgroup=name,
            showlegend=(k == 1), line=dict(color=col, width=2.5), marker=dict(size=7),
            hovertemplate=f"<b>{name}</b> %{{x}}: £%{{y:.2f}}<extra></extra>",
        ), row=1, col=k)
    gap = 0.2 if abs(t["TLI"].iloc[-1] - t["UK"].iloc[-1]) < 0.3 else 0
    for col_id, name, dy in [("TLI", "London", gap), ("UK", "UK", -gap)]:
        fig2.add_annotation(x=t.index[-1], y=t[col_id].iloc[-1] + dy, text=f"{name} £{t[col_id].iloc[-1]:.2f}",
                            xanchor="left", xshift=8, showarrow=False, font=dict(color=INK, size=12),
                            row=1, col=k)
fig2.update_yaxes(range=[0, 7], tickprefix="£", gridcolor=GRID, zeroline=False)
fig2.update_xaxes(range=[2016.5, YEAR + 2.3], dtick=2, showgrid=False, linecolor=BASE)
fig2.update_layout(hovermode="x unified", legend=dict(orientation="h", x=0, y=1.08))
style(fig2, "Sausage rolls carry a big London premium. Lattes carry almost none.",
      f"Median menu price, London vs UK, 2017–{YEAR}. Shading = London premium")
fig2.show()
fig2.write_html("chart2_sausage_vs_latte.html", include_plotlyjs="cdn")

# Download from the Colab file panel, or:
# from google.colab import files; files.download("chart1_london_premium.html"); files.download("chart2_sausage_vs_latte.html")
