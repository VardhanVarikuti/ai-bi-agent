import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


def generate_chart(df):

    if df is None or df.empty:
        return None

    df = df.copy()

    # ---------------------------------------------------------
    # 1. Single numeric KPI
    # ---------------------------------------------------------
    if len(df) == 1 and len(df.columns) == 1:

        value = df.iloc[0, 0]

        if pd.api.types.is_numeric_dtype(df.iloc[:, 0]):

            fig = go.Figure(
                go.Indicator(
                    mode="number",
                    value=float(value),
                    title={"text": str(df.columns[0]).replace("_", " ").title()}
                )
            )

            fig.update_layout(height=250)

            return fig

        return None

    # ---------------------------------------------------------
    # 2. Single row with categorical + numeric value
    # ---------------------------------------------------------
    if len(df) == 1 and len(df.columns) >= 2:

        numeric_columns = df.select_dtypes(
            include="number"
        ).columns.tolist()

        categorical_columns = [
            col for col in df.columns
            if col not in numeric_columns
        ]

        if numeric_columns and categorical_columns:

            category_col = categorical_columns[0]
            value_col = numeric_columns[0]

            category = str(df.iloc[0][category_col])
            value = float(df.iloc[0][value_col])

            fig = go.Figure(
                go.Indicator(
                    mode="number",
                    value=value,
                    title={
                        "text": f"{value_col.replace('_', ' ').title()}<br>{category_col.replace('_', ' ').title()}: {category}"
                    }
                )
            )

            fig.update_layout(height=250)

            return fig

    # ---------------------------------------------------------
    # 3. Two-column categorical + numeric data
    # ---------------------------------------------------------
    if len(df.columns) == 2:

        col1, col2 = df.columns

        if (
            pd.api.types.is_numeric_dtype(df[col2])
            and not pd.api.types.is_numeric_dtype(df[col1])
        ):

            fig = px.bar(
                df,
                x=col1,
                y=col2,
                title=f"{col2.replace('_', ' ').title()} by {col1.replace('_', ' ').title()}"
            )

            fig.update_layout(
                xaxis_title=col1.replace("_", " ").title(),
                yaxis_title=col2.replace("_", " ").title()
            )

            return fig

        if (
            pd.api.types.is_numeric_dtype(df[col1])
            and not pd.api.types.is_numeric_dtype(df[col2])
        ):

            fig = px.bar(
                df,
                x=col2,
                y=col1,
                title=f"{col1.replace('_', ' ').title()} by {col2.replace('_', ' ').title()}"
            )

            return fig

    # ---------------------------------------------------------
    # 4. Time series
    # ---------------------------------------------------------
    if "year" in df.columns and "month" in df.columns:

        df["date"] = pd.to_datetime(
            df["year"].astype(int).astype(str)
            + "-"
            + df["month"].astype(int).astype(str)
            + "-01"
        )

        numeric_columns = df.select_dtypes(
            include="number"
        ).columns.tolist()

        numeric_columns = [
            col for col in numeric_columns
            if col not in ["year", "month"]
        ]

        if numeric_columns:

            value_col = numeric_columns[0]

            fig = px.line(
                df,
                x="date",
                y=value_col,
                markers=True,
                title=f"{value_col.replace('_', ' ').title()} Trend"
            )

            fig.update_layout(
                xaxis_title="Date",
                yaxis_title=value_col.replace("_", " ").title()
            )

            return fig

    # ---------------------------------------------------------
    # 5. Yearly trend
    # ---------------------------------------------------------
    if "year" in df.columns:

        numeric_columns = df.select_dtypes(
            include="number"
        ).columns.tolist()

        numeric_columns = [
            col for col in numeric_columns
            if col != "year"
        ]

        if numeric_columns:

            value_col = numeric_columns[0]

            fig = px.line(
                df,
                x="year",
                y=value_col,
                markers=True,
                title=f"{value_col.replace('_', ' ').title()} by Year"
            )

            return fig

    # ---------------------------------------------------------
    # 6. Generic fallback
    # ---------------------------------------------------------
    numeric_columns = df.select_dtypes(
        include="number"
    ).columns.tolist()

    categorical_columns = [
        col for col in df.columns
        if col not in numeric_columns
    ]

    if numeric_columns and categorical_columns:

        category_col = categorical_columns[0]
        value_col = numeric_columns[0]

        fig = px.bar(
            df,
            x=category_col,
            y=value_col,
            title=f"{value_col.replace('_', ' ').title()} by {category_col.replace('_', ' ').title()}"
        )

        return fig

    return None