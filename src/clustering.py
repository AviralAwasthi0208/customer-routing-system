
import pandas as pd
import numpy as np
from sklearn.cluster import KMeans
import logging

logger = logging.getLogger(__name__)


def assign_territories(customers_df, salesmen_df):
    n_clusters = len(salesmen_df)
    coords = customers_df[['Latitude', 'Longitude']].values
    
    kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    customers_df['Cluster_ID'] = kmeans.fit_predict(coords)
    
    salesman_ids = salesmen_df['Salesman_ID'].values
    customers_df['Assigned_Salesman'] = customers_df['Cluster_ID'].map(lambda x: salesman_ids[x])
    
    logger.info("Territory assignment complete")
    
    return customers_df, kmeans


if __name__ == "__main__":
    from src.data_cleaning import load_and_clean_data
    from src.segmentation import segment_customers
    
    customers_df, salesmen_df, _ = load_and_clean_data(
        "data/customers.csv",
        "data/salesmen.csv"
    )
    customers_df, _ = segment_customers(customers_df)
    customers_df, kmeans = assign_territories(customers_df, salesmen_df)
    print(customers_df[['Customer_ID', 'Cluster_ID', 'Assigned_Salesman']].head())

