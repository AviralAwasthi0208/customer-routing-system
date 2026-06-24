
import pandas as pd
import logging

logger = logging.getLogger(__name__)


def generate_reports(customers_df, salesmen_df, routes, location_indices, node_info):
    route_details = []
    summary_data = []
    
    for vehicle_idx, route in enumerate(routes):
        salesman_id = salesmen_df.iloc[vehicle_idx]['Salesman_ID']
        salesman_name = salesmen_df.iloc[vehicle_idx]['Salesman_Name']
        
        route_str = []
        customer_count = 0
        
        for node_idx in route:
            info = node_info[node_idx]
            route_str.append(info['name'])
            if info['type'] == 'customer':
                customer_count += 1
        
        route_details.append({
            'Salesman_ID': salesman_id,
            'Salesman_Name': salesman_name,
            'Route': " → ".join(route_str),
            'Customers_Covered': customer_count
        })
        
        summary_data.append({
            'Salesman_ID': salesman_id,
            'Salesman_Name': salesman_name,
            'Customers_Covered': customer_count
        })
    
    route_details_df = pd.DataFrame(route_details)
    summary_df = pd.DataFrame(summary_data)
    
    return summary_df, route_details_df


def export_routes(route_details_df, filename="optimized_routes.csv"):
    route_details_df.to_csv(filename, index=False)
    logger.info(f"Routes exported to {filename}")


if __name__ == "__main__":
    print("Report generator ready")

