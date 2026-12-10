import pandas as pd
import plotly.express as px

from modules.chart_recommender import recommend_charts


# ==================================================
# PHASE 1: EXISTING CHART GENERATION
# ==================================================

def generate_charts(df):
    """
    Generate predefined charts for the Phase 1 analysis.
    """

    charts = {}

    numeric_columns = df.select_dtypes(
        include="number"
    ).columns.tolist()

    categorical_columns = df.select_dtypes(
        include=["object", "category", "bool"]
    ).columns.tolist()

    # Numeric column distribution charts
    for column in numeric_columns[:3]:

        fig = px.histogram(
            df,
            x=column,
            title=f"Distribution of {column}"
        )

        fig.update_layout(
            template="plotly_dark"
        )

        charts[f"histogram_{column}"] = fig.to_json()

    # Categorical column charts
    for column in categorical_columns[:3]:

        chart_df = (
            df[column]
            .astype(str)
            .value_counts()
            .reset_index()
        )

        chart_df.columns = [column, "Count"]

        fig = px.bar(
            chart_df,
            x=column,
            y="Count",
            title=f"Count of {column}"
        )

        fig.update_layout(
            template="plotly_dark"
        )

        charts[f"bar_{column}"] = fig.to_json()

    return charts


# ==================================================
# PHASE 2: DASHBOARD DATA
# ==================================================

def get_dashboard_data(df):
    """
    Return dataset statistics, column information,
    and smart chart recommendations.
    """

    numeric_columns = df.select_dtypes(
        include="number"
    ).columns.tolist()

    categorical_columns = df.select_dtypes(
        include=["object", "category", "bool"]
    ).columns.tolist()

    return {
        "rows": int(len(df)),
        "columns": int(len(df.columns)),
        "missing_values": int(
            df.isnull().sum().sum()
        ),
        "numeric_columns": numeric_columns,
        "categorical_columns": categorical_columns,
        "column_names": df.columns.tolist(),
        "recommendations": recommend_charts(df)
    }


# ==================================================
# PHASE 2: INTERACTIVE CHART BUILDER
# ==================================================

def create_chart(df, chart_type, x=None, y=None):
    """
    Generate interactive charts based on the
    selected chart type and dataset columns.
    """

    if df.empty:
        raise ValueError("Dataset is empty.")

    numeric_columns = df.select_dtypes(
        include="number"
    ).columns.tolist()

    # ==================================================
    # HEATMAP
    # ==================================================

    if chart_type == "heatmap":

        if len(numeric_columns) < 2:
            raise ValueError(
                "Heatmap requires at least two numeric columns."
            )

        correlation = df[numeric_columns].corr()

        fig = px.imshow(
            correlation,
            text_auto=True,
            title="Correlation Heatmap",
            color_continuous_scale="RdBu_r"
        )

    else:

        # ==================================================
        # X COLUMN VALIDATION
        # ==================================================

        if x is None or x not in df.columns:

            if chart_type in [
                "histogram",
                "box",
                "pie"
            ]:

                if numeric_columns:
                    x = numeric_columns[0]
                elif len(df.columns) > 0:
                    x = df.columns[0]
                else:
                    raise ValueError(
                        "Dataset has no usable columns."
                    )

            else:
                raise ValueError(
                    "Please select a valid X column for this chart."
                )

        # ==================================================
        # HISTOGRAM
        # ==================================================

        if chart_type == "histogram":

            fig = px.histogram(
                df,
                x=x,
                title=f"Distribution of {x}"
            )

        # ==================================================
        # BAR CHART
        # ==================================================

        elif chart_type == "bar":

            if (
                y
                and y in df.columns
                and pd.api.types.is_numeric_dtype(df[y])
            ):

                chart_df = (
                    df.groupby(
                        x,
                        as_index=False,
                        dropna=False
                    )[y]
                    .sum()
                )

                fig = px.bar(
                    chart_df,
                    x=x,
                    y=y,
                    title=f"{y} by {x}"
                )

            else:

                chart_df = (
                    df.groupby(
                        x,
                        dropna=False
                    )
                    .size()
                    .reset_index(name="Count")
                )

                fig = px.bar(
                    chart_df,
                    x=x,
                    y="Count",
                    title=f"Count by {x}"
                )

        # ==================================================
        # LINE CHART
        # ==================================================

        elif chart_type == "line":

            if not y or y not in df.columns:
                raise ValueError(
                    "Please select a valid Y column."
                )

            if not pd.api.types.is_numeric_dtype(df[y]):
                raise ValueError(
                    "Line chart requires a numeric Y column."
                )

            fig = px.line(
                df,
                x=x,
                y=y,
                title=f"{y} over {x}"
            )

        # ==================================================
        # SCATTER CHART
        # ==================================================

        elif chart_type == "scatter":

            if not y or y not in df.columns:
                raise ValueError(
                    "Please select a valid Y column."
                )

            if not pd.api.types.is_numeric_dtype(df[x]):
                raise ValueError(
                    "Scatter chart requires numeric X column."
                )

            if not pd.api.types.is_numeric_dtype(df[y]):
                raise ValueError(
                    "Scatter chart requires numeric Y column."
                )

            fig = px.scatter(
                df,
                x=x,
                y=y,
                title=f"{x} vs {y}"
            )

        # ==================================================
        # BOX PLOT
        # ==================================================

        elif chart_type == "box":

            fig = px.box(
                df,
                y=x,
                title=f"Outlier Analysis: {x}"
            )

        # ==================================================
        # PIE CHART
        # ==================================================

        elif chart_type == "pie":

            chart_df = (
                df[x]
                .astype(str)
                .value_counts()
                .reset_index()
            )

            chart_df.columns = [x, "Count"]

            fig = px.pie(
                chart_df,
                names=x,
                values="Count",
                title=f"Distribution of {x}"
            )

        # ==================================================
        # INVALID CHART TYPE
        # ==================================================

        else:

            raise ValueError(
                f"Unsupported chart type: {chart_type}"
            )

    # ==================================================
    # COMMON CHART STYLING
    # ==================================================

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#111827",
        plot_bgcolor="#111827",
        font_color="#F9FAFB",
        margin=dict(
            l=30,
            r=30,
            t=60,
            b=30
        )
    )

    return fig.to_json()