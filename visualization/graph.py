"""Plotly rendering for city and route tables."""

import math

import pandas as pd
import plotly.graph_objects as go


def graph_figure(cities, routes):
    """Draw available city coordinates and only routes with valid endpoints."""
    fig = go.Figure()
    if cities is None or not {"city_id", "latitude", "longitude"}.issubset(cities.columns):
        fig.update_layout(height=580, margin=dict(l=0, r=0, t=10, b=0))
        return fig

    city_data = cities.copy()
    city_data["latitude"] = pd.to_numeric(city_data["latitude"], errors="coerce")
    city_data["longitude"] = pd.to_numeric(city_data["longitude"], errors="coerce")
    city_data = city_data[city_data["latitude"].between(-90, 90) & city_data["longitude"].between(-180, 180)]
    city_data = city_data[city_data["latitude"].map(math.isfinite) & city_data["longitude"].map(math.isfinite)]
    idx = city_data.drop_duplicates("city_id").set_index("city_id")

    if routes is not None and {"origin", "destination"}.issubset(routes.columns):
        for route in routes.itertuples(index=False):
            if route.origin not in idx.index or route.destination not in idx.index:
                continue
            origin, destination = idx.loc[route.origin], idx.loc[route.destination]
            distance = getattr(route, "distance_km", "?")
            fig.add_trace(go.Scattergeo(
                lon=[origin.longitude, destination.longitude],
                lat=[origin.latitude, destination.latitude], mode="lines",
                line=dict(width=1, color="#A58A63"), opacity=0.25,
                showlegend=False,
                hovertemplate=f"{route.origin} → {route.destination}: {distance} km<extra></extra>",
            ))

    if not idx.empty:
        names = idx["name"] if "name" in idx.columns else idx.index
        fig.add_trace(go.Scattergeo(
            lon=idx.longitude, lat=idx.latitude, mode="markers+text", text=names,
            textposition="top center", marker=dict(size=8, color="#176B4D"),
        ))
    fig.update_geos(fitbounds="locations", visible=False, landcolor="#F4EBDD", showcountries=True)
    fig.update_layout(height=580, margin=dict(l=0, r=0, t=10, b=0))
    return fig
