
import requests
import pandas as pd
import numpy as np
import json
import os
import time
import logging

logger = logging.getLogger(__name__)

CACHE_FILE = "distance_cache.json"
OSRM_URL = "http://router.project-osrm.org"


def load_cache():
    if os.path.exists(CACHE_FILE):
        try:
            with open(CACHE_FILE, "r") as f:
                return json.load(f)
        except:
            pass
    return {}


def save_cache(cache):
    try:
        with open(CACHE_FILE, "w") as f:
            json.dump(cache, f)
    except Exception as e:
        logger.warning(f"Failed to save cache: {e}")


def generate_distance_matrix(locations):
    n = len(locations)
    if n == 0:
        return np.zeros((0, 0)), np.zeros((0, 0))
    
    cache = load_cache()
    # Create a unique key for the entire locations set to cache the whole matrix
    locs_tuple = tuple((round(lat, 6), round(lon, 6)) for lat, lon in locations)
    cache_key = f"matrix_{locs_tuple}"
    
    if cache_key in cache:
        logger.info("Using cached distance matrix")
        return np.array(cache[cache_key]["distance"]), np.array(cache[cache_key]["duration"])
    
    # Format coordinates for OSRM table API: lon,lat;lon,lat;...
    coords_str = ";".join([f"{lon},{lat}" for lat, lon in locations])
    url = f"{OSRM_URL}/table/v1/driving/{coords_str}?annotations=distance,duration"
    
    for attempt in range(3):
        try:
            logger.info(f"Fetching distance matrix from OSRM (attempt {attempt+1}/3)")
            response = requests.get(url, timeout=30)
            response.raise_for_status()
            data = response.json()
            
            if data['code'] == 'Ok':
                distance_matrix = np.array(data['distances'])
                duration_matrix = np.array(data['durations'])
                # Cache the result
                cache[cache_key] = {
                    "distance": distance_matrix.tolist(),
                    "duration": duration_matrix.tolist()
                }
                save_cache(cache)
                logger.info("Distance matrix generated and cached")
                return distance_matrix, duration_matrix
            else:
                logger.warning("OSRM returned code: %s", data['code'])
        except Exception as e:
            logger.warning(f"Attempt {attempt+1} failed: {e}")
            time.sleep(2)
    
    # Fallback to Euclidean distance if OSRM fails
    logger.error("Failed to get OSRM distance matrix, using Euclidean distance as fallback")
    return generate_euclidean_matrix(locations)


def generate_euclidean_matrix(locations):
    n = len(locations)
    distance_matrix = np.zeros((n, n))
    duration_matrix = np.zeros((n, n))
    for i in range(n):
        for j in range(n):
            if i != j:
                lat1, lon1 = locations[i]
                lat2, lon2 = locations[j]
                # Euclidean distance in meters (approximate)
                dist = np.sqrt((lat2 - lat1)**2 + (lon2 - lon1)**2) * 111000
                distance_matrix[i][j] = dist
                duration_matrix[i][j] = dist / 10  # Approx 36 km/h = 10 m/s
    return distance_matrix, duration_matrix


if __name__ == "__main__":
    test_locations = [
        (12.9716, 77.5946),
        (12.9352, 77.6245),
        (13.0358, 77.5970)
    ]
    dist_mat, dur_mat = generate_distance_matrix(test_locations)
    print("Distance matrix (meters):")
    print(dist_mat)
    print("Duration matrix (seconds):")
    print(dur_mat)

