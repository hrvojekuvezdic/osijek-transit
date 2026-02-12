# Helper functions for OSRM-related management commands:
# - osrm_generate_routes.py
# - osrm_simulate_vehicles.py

import requests
import polyline
from typing import List, Dict, Tuple
import math


def get_route_from_osrm(waypoints: List[Tuple[float, float]],
                        overview: str = 'full') -> Dict:

    # OSRM expects lng,lat format
    coords_str = ';'.join([f"{lng},{lat}" for lat, lng in waypoints])

    url = f"http://router.project-osrm.org/route/v1/foot/{coords_str}"

    params = {
        'overview': overview,
        'geometries': 'polyline',
        'steps': 'false'
    }

    response = requests.get(url, params=params)

    if response.status_code != 200:
        raise Exception(f"OSRM API error: {response.status_code}")

    data = response.json()

    if data['code'] != 'Ok':
        raise Exception(f"OSRM routing error: {data['code']}")

    route = data['routes'][0]

    encoded_polyline = route['geometry']
    decoded_coords = polyline.decode(encoded_polyline)

    return {
        'coordinates': decoded_coords,
        'distance': route['distance'],
        'duration': route['duration'],
    }


def interpolate_route_points(coordinates: List[Tuple[float, float]],
                             num_points: int = 100) -> List[Dict]:
    if len(coordinates) < 2:
        return [{'lat': lat, 'lng': lng} for lat, lng in coordinates]

    if len(coordinates) >= num_points:
        step = len(coordinates) / num_points
        result = []
        for i in range(num_points):
            idx = int(i * step)
            if idx >= len(coordinates):
                idx = len(coordinates) - 1
            lat, lng = coordinates[idx]
            result.append({'lat': lat, 'lng': lng})
        return result

    total_segments = len(coordinates) - 1
    points_per_segment = max(1, num_points // total_segments)

    result = []

    for i in range(total_segments):
        lat1, lng1 = coordinates[i]
        lat2, lng2 = coordinates[i + 1]

        for j in range(points_per_segment):
            t = j / points_per_segment
            lat = lat1 + (lat2 - lat1) * t
            lng = lng1 + (lng2 - lng1) * t
            result.append({'lat': lat, 'lng': lng})

    result.append({'lat': coordinates[-1][0], 'lng': coordinates[-1][1]})

    if len(result) > num_points:
        step = len(result) / num_points
        result = [result[int(i * step)] for i in range(num_points)]

    return result


def calculate_heading(point1: Dict, point2: Dict) -> float:
    lat1 = math.radians(point1['lat'])
    lat2 = math.radians(point2['lat'])
    lng1 = math.radians(point1['lng'])
    lng2 = math.radians(point2['lng'])

    dLng = lng2 - lng1

    x = math.sin(dLng) * math.cos(lat2)
    y = math.cos(lat1) * math.sin(lat2) - math.sin(lat1) * math.cos(lat2) * math.cos(dLng)

    heading = math.atan2(x, y)
    heading = math.degrees(heading)
    heading = (heading + 360) % 360

    return heading

def calculate_speed_near_station(base_speed, current_index, waypoints, stations_waypoints,
                                  slowdown_range=10, min_speed_factor=0.3):
    for station_idx in stations_waypoints:
        distance = abs(current_index - station_idx)

        if distance <= slowdown_range:
            t = distance / slowdown_range
            speed_factor = min_speed_factor + (1 - min_speed_factor) * math.sin(t * math.pi / 2)
            return base_speed * speed_factor

    return base_speed