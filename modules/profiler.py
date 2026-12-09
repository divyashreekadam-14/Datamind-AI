import pandas as pd


def profile_dataset(df):
    profile = {
        "rows": int(df.shape[0]),
        "columns": int(df.shape[1]),
        "column_names": df.columns.tolist(),
        "data_types": {},
        "missing_values": {},
        "duplicate_rows": int(df.duplicated().sum()),
        "numerical_summary": {}
    }

    for column in df.columns:
        profile["data_types"][column] = str(df[column].dtype)

        profile["missing_values"][column] = int(
            df[column].isnull().sum()
        )

    numerical_columns = df.select_dtypes(
        include="number"
    ).columns

    if len(numerical_columns) > 0:
        summary = df[numerical_columns].describe()

        profile["numerical_summary"] = (
            summary.round(2).to_dict()
        )

    return profile