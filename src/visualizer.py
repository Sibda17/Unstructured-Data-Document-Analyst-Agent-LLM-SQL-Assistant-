"""Conservative automatic chart selection for query results."""
from __future__ import annotations

import pandas as pd
import matplotlib.pyplot as plt
from pandas.api.types import is_numeric_dtype


def auto_visualize(
    df: pd.DataFrame,
    query_title: str = "Query Result",
    *,
    show: bool = True,
):
    """Return a Matplotlib figure for suitable results, or None for table fallback.

    Chart selection intentionally avoids guessing when a result is ambiguous.
    Set show=False in tests or headless environments.
    """
    if not isinstance(df, pd.DataFrame):
        raise TypeError("Visualization expects a pandas DataFrame.")
    if df.empty or len(df.columns) == 0:
        print("[Visualizer] No rows to chart.")
        return None

    numeric = [column for column in df.columns if is_numeric_dtype(df[column])]
    categorical = [column for column in df.columns if column not in numeric]
    fig, ax = plt.subplots(figsize=(9, 5))
    charted = False

    # Aggregation results: one category and one numeric measure.
    if len(df.columns) == 2 and len(numeric) == 1 and len(categorical) == 1:
        x_col, y_col = categorical[0], numeric[0]
        plot_df = df[[x_col, y_col]].dropna().sort_values(y_col, ascending=False).head(30)
        if not plot_df.empty:
            ax.bar(plot_df[x_col].astype(str), plot_df[y_col])
            ax.set_xlabel(str(x_col).replace("_", " ").title())
            ax.set_ylabel(str(y_col).replace("_", " ").title())
            ax.tick_params(axis="x", labelrotation=35)
            charted = True

    # Sentiment distribution is meaningful only when actual sentiment values exist.
    elif "sentiment_score" in df.columns and is_numeric_dtype(df["sentiment_score"]) and len(df) > 1:
        values = df["sentiment_score"].dropna()
        if not values.empty:
            ax.hist(values, bins=min(12, max(5, len(values) // 2)), edgecolor="black")
            ax.set_xlabel("Sentiment score (-1 to +1)")
            ax.set_ylabel("Number of documents")
            charted = True

    # Price distribution by category requires both suitable columns.
    elif (
        "price_mentioned" in df.columns
        and "category" in df.columns
        and is_numeric_dtype(df["price_mentioned"])
    ):
        plot_df = df[["category", "price_mentioned"]].dropna()
        groups = [
            group["price_mentioned"].to_numpy()
            for _, group in plot_df.groupby("category")
            if not group.empty
        ]
        labels = [
            str(name) for name, group in plot_df.groupby("category")
            if not group.empty
        ]
        if groups:
            ax.boxplot(groups, labels=labels)
            ax.set_xlabel("Category")
            ax.set_ylabel("Mentioned amount")
            ax.tick_params(axis="x", labelrotation=35)
            charted = True

    if not charted:
        plt.close(fig)
        print(f"\n--- {query_title} (table results) ---")
        print(df.to_string(index=False))
        return None

    ax.set_title(query_title or "Query Result")
    fig.tight_layout()
    if show:
        plt.show()
    return fig
