
import pandas as pd
import logging

logger = logging.getLogger(__name__)


def segment_customers(customers_df):
    def get_tier(revenue):
        if revenue > 50000:
            return "High"
        elif revenue > 20000:
            return "Medium"
        else:
            return "Low"
    
    customers_df['Customer_Tier'] = customers_df['Revenue'].apply(get_tier)
    
    tier_counts = customers_df['Customer_Tier'].value_counts().to_dict()
    
    logger.info("Customer segmentation complete: %s", tier_counts)
    
    return customers_df, tier_counts


if __name__ == "__main__":
    from src.data_cleaning import load_and_clean_data
    
    customers_df, _, _ = load_and_clean_data(
        "data/customers.csv",
        "data/salesmen.csv"
    )
    customers_df, tier_counts = segment_customers(customers_df)
    print(customers_df.head())
    print("Tier counts:", tier_counts)

