
import streamlit as st
import pandas as pd
import os
import tempfile
from src.data_cleaning import load_and_clean_data
from src.segmentation import segment_customers
from src.clustering import assign_territories
from src.distance_matrix import generate_distance_matrix, generate_euclidean_matrix
from src.route_optimizer import solve_vrp
from src.visualization import create_route_map
from src.report_generator import generate_reports, export_routes

st.set_page_config(page_title="Dynamic Customer Routing System", layout="wide")
st.title("🚗 Dynamic Customer Routing System")

st.sidebar.header("Upload Data")
customers_file = st.sidebar.file_uploader("Upload Customers CSV", type=["csv"])
salesmen_file = st.sidebar.file_uploader("Upload Salesmen CSV", type=["csv"])

st.sidebar.header("Options")
use_euclidean = st.sidebar.checkbox("Use Fast Euclidean Distance (great for 100+ customers)", value=False)

if customers_file and salesmen_file:
    with tempfile.TemporaryDirectory() as tmpdir:
        customers_path = os.path.join(tmpdir, "customers.csv")
        salesmen_path = os.path.join(tmpdir, "salesmen.csv")
        
        with open(customers_path, "wb") as f:
            f.write(customers_file.getbuffer())
        with open(salesmen_path, "wb") as f:
            f.write(salesmen_file.getbuffer())
        
        try:
            customers_df, salesmen_df, cleaning_summary = load_and_clean_data(customers_path, salesmen_path)
            customers_df, tier_counts = segment_customers(customers_df)
            customers_df, kmeans = assign_territories(customers_df, salesmen_df)
            
            st.header("Data Overview")
            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Total Customers", cleaning_summary["Total Customers"])
            col2.metric("Valid Customers", cleaning_summary["Valid Customers"])
            col3.metric("High Tier Customers", tier_counts.get("High", 0))
            col4.metric("Number of Salesmen", len(salesmen_df))
            
            if st.sidebar.button("Generate Routes"):
                with st.spinner("Generating routes... This may take a few minutes."):
                    # Prepare data: each salesman's cluster gets their own VRP
                    all_routes = []
                    total_total_distance = 0
                    all_node_info = []
                    all_locations = []
                    current_node_idx = 0
                    
                    for salesman_idx, (_, salesman_row) in enumerate(salesmen_df.iterrows()):
                        # Get customers assigned to this salesman
                        cluster_customers = customers_df[customers_df['Assigned_Salesman'] == salesman_row['Salesman_ID']]
                        
                        if len(cluster_customers) == 0:
                            all_routes.append([0, 0])  # Just go from and to depot
                            continue
                        
                        # Prepare locations for this salesman: [depot, customer1, customer2, ...]
                        salesman_locations = [(salesman_row['Home_Latitude'], salesman_row['Home_Longitude'])]
                        salesman_node_info = [{
                            "type": "depot",
                            "name": f"Depot {salesman_row['Salesman_Name']}",
                            "salesman_idx": salesman_idx
                        }]
                        
                        for _, customer_row in cluster_customers.iterrows():
                            salesman_locations.append((customer_row['Latitude'], customer_row['Longitude']))
                            salesman_node_info.append({
                                "type": "customer",
                                "name": customer_row['Customer_Name'],
                                "customer_id": customer_row['Customer_ID']
                            })
                        
                        # Generate distance matrix for this salesman's cluster
                        if use_euclidean:
                            st.info(f"Generating fast Euclidean distance matrix for {salesman_row['Salesman_Name']} ({len(cluster_customers)} customers)...")
                            distance_matrix, duration_matrix = generate_euclidean_matrix(salesman_locations)
                        else:
                            st.info(f"Generating OSRM distance matrix for {salesman_row['Salesman_Name']} ({len(cluster_customers)} customers)...")
                            distance_matrix, duration_matrix = generate_distance_matrix(salesman_locations)
                        
                        # Solve VRP for this salesman
                        st.info(f"Solving VRP for {salesman_row['Salesman_Name']}...")
                        salesman_routes, salesman_total_dist = solve_vrp(
                            distance_matrix,
                            num_vehicles=1,
                            depot=0
                        )
                        
                        # Adjust route node indices to global indices
                        adjusted_route = [current_node_idx + node_idx for node_idx in salesman_routes[0]]
                        all_routes.append(adjusted_route)
                        total_total_distance += salesman_total_dist
                        
                        # Add to global locations and node info
                        all_locations.extend(salesman_locations)
                        all_node_info.extend(salesman_node_info)
                        current_node_idx += len(salesman_locations)
                    
                    summary_df, route_details_df = generate_reports(
                        customers_df,
                        salesmen_df,
                        all_routes,
                        all_locations,
                        all_node_info
                    )
                    
                    st.info("Creating interactive map...")
                    map_obj = create_route_map(
                        customers_df,
                        salesmen_df,
                        all_routes,
                        all_locations,
                        "routes_map.html"
                    )
                    
                    st.header("Optimization Results")
                    st.subheader("Route Summary")
                    st.dataframe(summary_df)
                    
                    st.subheader("Route Details")
                    for idx, row in route_details_df.iterrows():
                        with st.expander(f"Route for {row['Salesman_Name']}"):
                            st.write(row['Route'])
                    
                    st.subheader("Interactive Map")
                    if os.path.exists("routes_map.html"):
                        with open("routes_map.html", "r", encoding="utf-8") as f:
                            map_html = f.read()
                        st.components.v1.html(map_html, height=600)
                    
                    st.subheader("Download Optimized Routes")
                    export_routes(route_details_df, "optimized_routes.csv")
                    with open("optimized_routes.csv", "rb") as f:
                        st.download_button(
                            label="Download Routes CSV",
                            data=f,
                            file_name="optimized_routes.csv",
                            mime="text/csv"
                        )
                    
                    st.success(f"Route generation complete! Total distance: {total_total_distance:.0f} meters!")
            
        except Exception as e:
            st.error(f"An error occurred: {e}")
else:
    st.info("Please upload both Customers CSV and Salesmen CSV files to get started.")

