def apply_filter(df, column=None, value=None):
    if column is None or value is None:
        return df

    if column not in df.columns:
        return df

    if value == "":
        return df

    filtered = df[
        df[column].astype(str) == str(value)
    ]

    return filtered