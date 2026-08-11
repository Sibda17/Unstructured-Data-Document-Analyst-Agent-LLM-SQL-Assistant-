import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

def auto_visualize(df: pd.DataFrame, query_title: str = "Query Result") -> None:
    """Generates dynamic plots based on DataFrame layout and column types."""
    if df.empty:
        print("[Visualizer] Output dataset is empty. No plots to render.")
        return

    sns.set_theme(style="whitegrid")
    fig, ax = plt.subplots(figsize=(8, 4.5))

    # Case 1: Categorical vs Numeric Aggregation
    if len(df.columns) == 2 and df.dtypes.iloc[1] in ['int64', 'float64', 'float32']:
        x_col, y_col = df.columns[0], df.columns[1]
        sns.barplot(data=df, x=x_col, y=y_col, palette="viridis", ax=ax)
        ax.set_title(f"{query_title}: {y_col.replace('_', ' ').title()} by {x_col.replace('_', ' ').title()}", fontsize=12, fontweight='bold')
        ax.set_xlabel(x_col.replace('_', ' ').title())
        ax.set_ylabel(y_col.replace('_', ' ').title())
        plt.xticks(rotation=30)

    # Case 2: Sentiment Score Distribution
    elif "sentiment_score" in df.columns and len(df) > 1:
        sns.histplot(df["sentiment_score"], kde=True, color="teal", bins=5, ax=ax)
        ax.set_title(f"{query_title}: Sentiment Score Distribution", fontsize=12, fontweight='bold')
        ax.set_xlabel("Sentiment Score (-1.0 to +1.0)")
        ax.set_ylabel("Frequency")

    # Case 3: Price vs Category Distribution
    elif "price_mentioned" in df.columns and "category" in df.columns:
        sns.boxplot(data=df, x="category", y="price_mentioned", palette="magma", ax=ax)
        ax.set_title(f"{query_title}: Price Distribution by Category", fontsize=12, fontweight='bold')
        ax.set_xlabel("Category")
        ax.set_ylabel("Price Mentioned ($)")

    # Default Fallback: Table Display
    else:
        print(f"\n--- {query_title} (Tabular Results) ---")
        print(df.to_string(index=False))
        plt.close(fig)
        return

    plt.tight_layout()
    plt.show()
