
import pandas as pd
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def load_and_clean_data(customers_path, salesmen_path):
    customers_df = pd.read_csv(customers_path)
    salesmen_df = pd.read_csv(salesmen_path)
    
    logger.info("Loaded customers and salesmen data")
    
    total_customers = len(customers_df)
    duplicates_removed = customers_df.duplicated().sum()
    customers_df = customers_df.drop_duplicates()
    
    missing_values = customers_df[['Latitude', 'Longitude']].isnull().sum()
    total_missing = missing_values.sum()
    
    customers_df = customers_df.dropna(subset=['Latitude', 'Longitude'])
    
    valid_mask = (
        (customers_df['Latitude'].between(-90, 90)) &
        (customers_df['Longitude'].between(-180, 180))
    )
    customers_df = customers_df[valid_mask]
    
    valid_customers = len(customers_df)
    
    summary = {
        "Total Customers": total_customers,
        "Duplicates Removed": duplicates_removed,
        "Missing Values Found": total_missing,
        "Valid Customers": valid_customers
    }
    
    logger.info("Data cleaning complete: %s", summary)
    
    return customers_df, salesmen_df, summary


if __name__ == "__main__":
    customers_df, salesmen_df, summary = load_and_clean_data(
        "data/customers.csv",
        "data/salesmen.csv"
    )
    print(summary)

