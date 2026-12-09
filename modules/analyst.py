import pandas as pd


def analyze_dataset(df):
    insights = []

    numerical_columns = df.select_dtypes(
        include="number"
    ).columns

    for column in numerical_columns:
        series = df[column].dropna()

        if series.empty:
            continue

        insights.append({
            "column": column,
            "mean": round(float(series.mean()), 2),
            "median": round(float(series.median()), 2),
            "maximum": round(float(series.max()), 2),
            "minimum": round(float(series.min()), 2)
        })

    categorical_columns = df.select_dtypes(
        exclude="number"
    ).columns

    for column in categorical_columns:
        if df[column].dropna().empty:
            continue

        top_value = df[column].value_counts().idxmax()

        insights.append({
            "column": column,
            "most_common_value": str(top_value),
            "frequency": int(
                df[column].value_counts().iloc[0]
            )
        })

    return insights