import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

def detect_chart_type(df: pd.DataFrame):

    numeric_cols = df.select_dtypes(include=["number"]).columns.tolist()
    col_names = [col.lower() for col in df.columns]

    # KPI card (single value)
    if len(df) == 1 and len(numeric_cols) == 1:
        return "kpi"

    # Time-series detection (year/month/date in column name)
    if any("year" in col or "month" in col or "date" in col for col in col_names):
        if len(numeric_cols) >= 1:
            return "line"

    # Category vs numeric
    if len(df.columns) == 2 and len(numeric_cols) == 1:
        return "bar"

    return "table"


def generate_chart(df: pd.DataFrame):

    chart_type = detect_chart_type(df)

    if chart_type == "kpi":
        value = df.iloc[0, 0]
        fig = go.Figure()
        fig.add_trace(go.Indicator(
            mode="number",
            value=value,
            title={"text": df.columns[0]}
        ))
        fig.update_layout(height=300)
        return fig

    elif chart_type == "line":

        df_copy = df.copy()

        # If year and month exist → multi-line chart
        if "year" in df_copy.columns and "month" in df_copy.columns:
            df_copy["year"] = df_copy["year"].astype(int)
            df_copy["month"] = df_copy["month"].astype(int)

            df_copy = df_copy.sort_values(["year", "month"])

            y_col = df_copy.select_dtypes(include=["number"]).columns[-1]

            fig = px.line(
                df_copy,
                x="month",
                y=y_col,
                color="year",
                markers=True
            )

            fig.update_layout(xaxis=dict(tickmode="linear"))

        # If only year exists
        elif "year" in df_copy.columns:
            df_copy["year"] = df_copy["year"].astype(int)
            df_copy = df_copy.sort_values("year")

            y_col = df_copy.select_dtypes(include=["number"]).columns[-1]

            fig = px.line(df_copy, x="year", y=y_col, markers=True)

        else:
            x_col = df_copy.columns[0]
            y_col = df_copy.select_dtypes(include=["number"]).columns[-1]
            fig = px.line(df_copy, x=x_col, y=y_col, markers=True)

        return fig

    elif chart_type == "bar":
        x_col = df.columns[0]
        y_col = df.columns[1]

        fig = px.bar(df, x=x_col, y=y_col)
        return fig

    return None