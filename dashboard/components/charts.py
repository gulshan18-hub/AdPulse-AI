"""Plotly chart helpers with explicit empty behavior."""


def empty_figure(title: str):
    """Return a Plotly figure placeholder when no data exists."""
    try:
        import plotly.graph_objects as go
    except ImportError as exc:
        raise RuntimeError("Plotly is required for dashboard charts") from exc

    figure = go.Figure()
    figure.update_layout(
        title=title,
        xaxis={"visible": False},
        yaxis={"visible": False},
        annotations=[{
            "text": "No data available",
            "xref": "paper",
            "yref": "paper",
            "showarrow": False,
            "font": {"size": 16},
        }],
        margin={"l": 20, "r": 20, "t": 50, "b": 20},
    )
    return figure
