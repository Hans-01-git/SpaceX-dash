import pandas as pd
import dash
from dash import dcc, html, Input, Output
import plotly.express as px
from pathlib import Path

# ---------- Load data ----------
local_path = Path("/home/project/datasets/spacex_launch_dash.csv")
if local_path.exists():
    spacex_df = pd.read_csv(local_path)
else:
    # fallback URL used in the IBM lab
    url = url = "https://cf-courses-data.s3.us.cloud-object-storage.appdomain.cloud/IBM-DS0321EN-SkillsNetwork/datasets/spacex_launch_dash.csv"
    spacex_df = pd.read_csv(url)

min_payload = spacex_df["Payload Mass (kg)"].min()
max_payload = spacex_df["Payload Mass (kg)"].max()

# ---------- Build app ----------
app = dash.Dash(__name__)

app.layout = html.Div(
    [
        html.H1(
            "SpaceX Launch Records Dashboard",
            style={"textAlign": "center", "color": "#503D36", "font-size": 24},
        ),

        # Launch Site dropdown
        dcc.Dropdown(
            id="site-dropdown",
            options=([{"label": "All Sites", "value": "ALL"}] +
                     [{"label": s, "value": s}
                      for s in sorted(spacex_df["Launch Site"].unique())]),
            value="ALL",
            placeholder="Select a Launch Site",
            searchable=True,
            style={"width": "60%"},
        ),

        html.Br(),

        # Pie chart of successes
        dcc.Graph(id="success-pie-chart"),

        html.Br(),
        html.P("Payload range (Kg):"),

        # Payload slider
        dcc.RangeSlider(
            id="payload-slider",
            min=float(min_payload),
            max=float(max_payload),
            step=1000,
            value=[float(min_payload), float(max_payload)],
            marks={
                int(min_payload): str(int(min_payload)),
                int(max_payload): str(int(max_payload)),
            },
        ),

        html.Br(),

        # Scatter chart
        dcc.Graph(id="success-payload-scatter-chart"),
    ],
    style={"padding": "20px"},
)

# ---------- Callbacks ----------

# Task 2: update pie chart
@app.callback(
    Output("success-pie-chart", "figure"),
    Input("site-dropdown", "value"),
)
def update_pie(selected_site):
    if selected_site == "ALL":
        # Sum of successful launches (class==1) per site
        df_sum = (spacex_df.groupby("Launch Site")["class"]
                  .sum()
                  .reset_index(name="successes"))
        fig = px.pie(df_sum, values="successes", names="Launch Site",
                     title="Total Success Launches by Site")
    else:
        df_site = spacex_df[spacex_df["Launch Site"] == selected_site]
        fig = px.pie(df_site, names="class",
                     title=f"Success vs Failure for {selected_site}")
        fig.update_traces(textposition="inside", textinfo="percent+label")
    return fig

# Task 4: update scatter using site + payload filter
@app.callback(
    Output("success-payload-scatter-chart", "figure"),
    [Input("site-dropdown", "value"),
     Input("payload-slider", "value")]
)
def update_scatter(selected_site, payload_range):
    low, high = payload_range
    dff = spacex_df[(spacex_df["Payload Mass (kg)"] >= low) &
                    (spacex_df["Payload Mass (kg)"] <= high)]
    if selected_site != "ALL":
        dff = dff[dff["Launch Site"] == selected_site]

    fig = px.scatter(
        dff,
        x="Payload Mass (kg)",
        y="class",
        color="Booster Version Category",
        title=("Correlation between Payload and Success"
               if selected_site == "ALL"
               else f"Payload vs Success for {selected_site}"),
    )
    return fig

# ---------- Run server ----------
if __name__ == "__main__":
  app.run(debug = True)
    