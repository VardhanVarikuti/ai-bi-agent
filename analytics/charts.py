import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


# ==========================================================
# Helper Functions
# ==========================================================

def format_label(column_name):
    return str(column_name).replace("_", " ").title()


def get_numeric_columns(df):
    numeric_columns = []

    for column in df.columns:

        if pd.api.types.is_numeric_dtype(df[column]):
            numeric_columns.append(column)

    return numeric_columns


def get_datetime_columns(df):
    datetime_columns = []

    for column in df.columns:

        if pd.api.types.is_datetime64_any_dtype(df[column]):
            datetime_columns.append(column)

    return datetime_columns


# ==========================================================
# Main Chart Generator
# ==========================================================

def generate_chart(df):

    if df is None or df.empty:
        return None

    df = df.copy()

    # Remove completely empty columns
    df = df.dropna(axis=1, how="all")

    if df.empty:
        return None

    numeric_columns = get_numeric_columns(df)
    datetime_columns = get_datetime_columns(df)

    # ======================================================
    # 1. Single Numeric KPI
    # ======================================================

    if len(df) == 1 and len(numeric_columns) == 1:

        value_col = numeric_columns[0]

        value = pd.to_numeric(
            df.iloc[0][value_col],
            errors="coerce"
        )

        if pd.isna(value):
            return None

        fig = go.Figure(
            go.Indicator(
                mode="number",
                value=float(value),
                title={
                    "text": format_label(value_col)
                }
            )
        )

        fig.update_layout(
            height=250,
            margin=dict(
                l=20,
                r=20,
                t=60,
                b=20
            )
        )

        return fig

    # ======================================================
    # 2. Datetime + Numeric
    #
    # IMPORTANT:
    # This comes BEFORE generic 2-column handling.
    #
    # Example:
    #
    # month       revenue
    # 2017-01     337241
    # 2017-02     433023
    #
    # => LINE CHART
    # ======================================================

    if datetime_columns and numeric_columns:

        date_col = datetime_columns[0]

        value_columns = [
            column
            for column in numeric_columns
            if column != date_col
        ]

        if value_columns:

            value_col = value_columns[0]

            temp_df = df.copy()

            temp_df[date_col] = pd.to_datetime(
                temp_df[date_col],
                errors="coerce"
            )

            temp_df[value_col] = pd.to_numeric(
                temp_df[value_col],
                errors="coerce"
            )

            temp_df = temp_df.dropna(
                subset=[date_col, value_col]
            )

            temp_df = temp_df.sort_values(
                date_col
            )

            fig = px.line(
                temp_df,
                x=date_col,
                y=value_col,
                markers=True,
                title=f"{format_label(value_col)} Trend"
            )

            fig.update_layout(
                xaxis_title=format_label(date_col),
                yaxis_title=format_label(value_col),
                hovermode="x unified"
            )

            return fig

    # ======================================================
    # 3. Year + Numeric
    #
    # 2-3 years  -> BAR CHART
    # 4+ years   -> LINE CHART
    # ======================================================

    if "year" in df.columns and numeric_columns:

        value_columns = [
            column
            for column in numeric_columns
            if column != "year"
        ]

        if value_columns:

            value_col = value_columns[0]

            temp_df = df.copy()

            temp_df["year"] = pd.to_numeric(
                temp_df["year"],
                errors="coerce"
            )

            temp_df[value_col] = pd.to_numeric(
                temp_df[value_col],
                errors="coerce"
            )

            temp_df = temp_df.dropna(
                subset=["year", value_col]
            )

            temp_df = temp_df.sort_values(
                "year"
            )

            unique_years = temp_df["year"].nunique()

            # ----------------------------------------------
            # Direct comparison
            # ----------------------------------------------

            if unique_years <= 3:

                fig = px.bar(
                    temp_df,
                    x="year",
                    y=value_col,
                    title=f"{format_label(value_col)} by Year",
                    text_auto=".2s"
                )

                fig.update_layout(
                    xaxis_title="Year",
                    yaxis_title=format_label(value_col),
                    hovermode="x unified"
                )

                return fig

            # ----------------------------------------------
            # Actual yearly trend
            # ----------------------------------------------

            fig = px.line(
                temp_df,
                x="year",
                y=value_col,
                markers=True,
                title=f"{format_label(value_col)} Trend"
            )

            fig.update_layout(
                xaxis_title="Year",
                yaxis_title=format_label(value_col),
                hovermode="x unified"
            )

            return fig

    # ======================================================
    # 4. Year + Month
    #
    # Handles results where SQL returns:
    #
    # year | month | revenue
    #
    # ======================================================

    if (
        "year" in df.columns
        and "month" in df.columns
        and numeric_columns
    ):

        value_columns = [
            column
            for column in numeric_columns
            if column not in ["year", "month"]
        ]

        if value_columns:

            value_col = value_columns[0]

            temp_df = df.copy()

            temp_df["year"] = pd.to_numeric(
                temp_df["year"],
                errors="coerce"
            )

            temp_df["month"] = pd.to_numeric(
                temp_df["month"],
                errors="coerce"
            )

            temp_df = temp_df.dropna(
                subset=["year", "month", value_col]
            )

            temp_df["date"] = pd.to_datetime(
                temp_df["year"].astype(int).astype(str)
                + "-"
                + temp_df["month"].astype(int).astype(str)
                + "-01",
                errors="coerce"
            )

            temp_df = temp_df.dropna(
                subset=["date"]
            )

            temp_df = temp_df.sort_values(
                "date"
            )

            fig = px.line(
                temp_df,
                x="date",
                y=value_col,
                markers=True,
                title=f"{format_label(value_col)} Trend"
            )

            fig.update_layout(
                xaxis_title="Date",
                yaxis_title=format_label(value_col),
                hovermode="x unified"
            )

            return fig

    # ======================================================
    # 5. Single Row: Category + Numeric
    #
    # Example:
    #
    # region | revenue
    # RR     | 1234567
    #
    # => KPI
    # ======================================================

    categorical_columns = [
        column
        for column in df.columns
        if column not in numeric_columns
    ]

    if (
        len(df) == 1
        and categorical_columns
        and numeric_columns
    ):

        category_col = categorical_columns[0]
        value_col = numeric_columns[0]

        value = pd.to_numeric(
            df.iloc[0][value_col],
            errors="coerce"
        )

        if pd.isna(value):
            return None

        category = str(
            df.iloc[0][category_col]
        )

        fig = go.Figure(
            go.Indicator(
                mode="number",
                value=float(value),
                title={
                    "text": (
                        f"{format_label(value_col)}"
                        f"<br>"
                        f"{format_label(category_col)}: {category}"
                    )
                }
            )
        )

        fig.update_layout(
            height=250,
            margin=dict(
                l=20,
                r=20,
                t=70,
                b=20
            )
        )

        return fig

    # ======================================================
    # 6. Categorical + Numeric
    #
    # Default:
    #     Vertical bar chart
    #
    # Large / label-heavy result:
    #     Limit to Top 15 and use horizontal bar
    #
    # ======================================================

    if categorical_columns and numeric_columns:

        category_col = categorical_columns[0]
        value_col = numeric_columns[0]

        temp_df = df.copy()

        # Make sure the value column is numeric
        temp_df[value_col] = pd.to_numeric(
            temp_df[value_col],
            errors="coerce"
        )

        temp_df = temp_df.dropna(
            subset=[value_col]
        )

        # Sort by value
        temp_df = temp_df.sort_values(
            value_col,
            ascending=False
        )

        category_count = temp_df[
            category_col
        ].nunique()

        # ==================================================
        # Large categorical result
        #
        # Avoid rendering hundreds of categories.
        # Use Top 15 and horizontal bars only when needed.
        # ==================================================

        if category_count > 15:

            temp_df = temp_df.head(15)

            fig = px.bar(
                temp_df,
                x=value_col,
                y=category_col,
                orientation="h",
                title=(
                    f"Top 15 {format_label(category_col)} "
                    f"by {format_label(value_col)}"
                ),
                text_auto=".2s"
            )

            fig.update_layout(
                xaxis_title=format_label(value_col),
                yaxis_title=format_label(category_col),
                yaxis={
                    "categoryorder": "total ascending"
                },
                hovermode="y unified"
            )

            return fig

        # ==================================================
        # Normal categorical result
        #
        # Use vertical bars by default.
        # Works well with our wide dashboard layout.
        # ==================================================

        fig = px.bar(
            temp_df,
            x=category_col,
            y=value_col,
            title=(
                f"{format_label(value_col)} by "
                f"{format_label(category_col)}"
            ),
            text_auto=".2s"
        )

        fig.update_layout(
            xaxis_title=format_label(category_col),
            yaxis_title=format_label(value_col),
            hovermode="x unified"
        )

        # Improve readability for moderately sized
        # categorical results.
        if category_count >= 8:
            fig.update_xaxes(
                tickangle=-45
            )

        return fig

    # ======================================================
    # 7. No Suitable Visualization
    # ======================================================

    return None