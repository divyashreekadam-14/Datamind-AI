import pandas as pd


def clean_dataset(df):
    cleaned_df = df.copy()

    # Remove duplicate records
    cleaned_df = cleaned_df.drop_duplicates()

    # Fill missing numerical values with median
    numerical_columns = cleaned_df.select_dtypes(
        include="number"
    ).columns

    for column in numerical_columns:
        median_value = cleaned_df[column].median()

        cleaned_df[column] = cleaned_df[column].fillna(
            median_value
        )

    # Fill missing categorical values with mode
    categorical_columns = cleaned_df.select_dtypes(
        exclude="number"
    ).columns

    for column in categorical_columns:
        mode_values = cleaned_df[column].mode()

        if not mode_values.empty:
            cleaned_df[column] = cleaned_df[column].fillna(
                mode_values.iloc[0]
            )

    return cleaned_df