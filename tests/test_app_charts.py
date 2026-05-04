import pandas as pd
import plotly.graph_objects as go
from src.app.charts import vulnerability_bar_chart


def test_vulnerability_bar_chart_returns_figure() -> None:
    dataframe = pd.DataFrame(
        {
            "bank_id": ["A", "B"],
            "country_code": ["IT", "DE"],
            "vulnerability_score": [70.0, 60.0],
            "cet1_ratio_transitional": [0.12, 0.15],
            "leverage_ratio_transitional": [0.05, 0.06],
            "rwa_density": [0.4, 0.3],
            "npl_proxy_ratio": [0.01, 0.02],
            "sovereign_hhi": [0.5, 0.4],
            "macro_country_risk_score": [0.6, 0.5],
            "total_risk_exposure_amount": [100.0, 200.0],
        }
    )

    figure = vulnerability_bar_chart(dataframe)

    assert isinstance(figure, go.Figure)
