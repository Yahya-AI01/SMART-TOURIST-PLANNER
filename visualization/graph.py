import plotly.graph_objects as go
def graph_figure(cities,routes):
    """Trace les villes et les arêtes géographiques."""
    idx=cities.set_index("city_id"); fig=go.Figure()
    for r in routes.itertuples(index=False):
        if r.origin not in idx.index or r.destination not in idx.index: continue
        a,b=idx.loc[r.origin],idx.loc[r.destination]
        fig.add_trace(go.Scattergeo(lon=[a.longitude,b.longitude],lat=[a.latitude,b.latitude],
            mode="lines",line=dict(width=1,color="#A58A63"),opacity=.25,showlegend=False,
            hovertemplate=f"{r.origin} → {r.destination}: {r.distance_km} km<extra></extra>"))
    fig.add_trace(go.Scattergeo(lon=cities.longitude,lat=cities.latitude,mode="markers+text",
        text=cities.name,textposition="top center",marker=dict(size=8,color="#176B4D")))
    fig.update_geos(fitbounds="locations",visible=False,landcolor="#F4EBDD",showcountries=True)
    fig.update_layout(height=580,margin=dict(l=0,r=0,t=10,b=0))
    return fig
