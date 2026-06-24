
import folium
import pandas as pd
import logging

logger = logging.getLogger(__name__)

COLORS = ['red', 'blue', 'green', 'purple', 'orange', 'darkred', 'lightred', 'beige', 'darkblue', 'darkgreen', 'cadetblue', 'darkpurple', 'white', 'pink', 'lightblue', 'lightgreen', 'gray', 'black', 'lightgray']


def create_route_map(customers_df, salesmen_df, routes, location_indices, output_file="routes_map.html"):
    if len(salesmen_df) == 0:
        logger.warning("No salesmen data")
        return None
    
    center_lat = salesmen_df.iloc[0]['Home_Latitude']
    center_lon = salesmen_df.iloc[0]['Home_Longitude']
    
    m = folium.Map(location=[center_lat, center_lon], zoom_start=12)
    
    for idx, row in salesmen_df.iterrows():
        folium.Marker(
            [row['Home_Latitude'], row['Home_Longitude']],
            popup=f"Depot: {row['Salesman_Name']}",
            icon=folium.Icon(color='black', icon='home')
        ).add_to(m)
    
    for idx, row in customers_df.iterrows():
        popup_text = f"""
        <b>{row['Customer_Name']}</b><br>
        Revenue: {row['Revenue']}<br>
        Tier: {row['Customer_Tier']}
        """
        folium.CircleMarker(
            [row['Latitude'], row['Longitude']],
            radius=6,
            popup=folium.Popup(popup_text, max_width=300),
            color='blue',
            fill=True,
            fill_color='blue'
        ).add_to(m)
    
    for vehicle_idx, route in enumerate(routes):
        route_coords = []
        for node_idx in route:
            route_coords.append(location_indices[node_idx])
        
        color = COLORS[vehicle_idx % len(COLORS)]
        folium.PolyLine(
            route_coords,
            color=color,
            weight=5,
            opacity=0.7
        ).add_to(m)
    
    m.save(output_file)
    logger.info(f"Map saved to {output_file}")
    return m


if __name__ == "__main__":
    print("Visualization module ready")

