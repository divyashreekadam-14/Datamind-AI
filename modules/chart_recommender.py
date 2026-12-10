import pandas as pd


def recommend_charts(df):
    numeric = df.select_dtypes(include="number").columns.tolist()

    categorical = df.select_dtypes(
        include=["object", "category", "bool"]
    ).columns.tolist()

    recommendations = []

    if numeric:
        recommendations.append({
            "type": "histogram",
            "title": "Distribution Analysis",
            "x": numeric[0]
        })

    if categorical and numeric:
        recommendations.append({
            "type": "bar",
            "title": "Category-wise Comparison",
            "x": categorical[0],
            "y": numeric[0]
        })

    if len(numeric) >= 2:
        recommendations.append({
            "type": "scatter",
            "title": "Relationship Analysis",
            "x": numeric[0],
            "y": numeric[1]
        })

        recommendations.append({
            "type": "heatmap",
            "title": "Correlation Analysis"
        })

    if categorical:
        recommendations.append({
            "type": "pie",
            "title": "Category Distribution",
            "x": categorical[0]
        })

    if numeric:
        recommendations.append({
            "type": "box",
            "title": "Outlier Analysis",
            "x": numeric[0]
        })

    return recommendations