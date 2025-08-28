import networkx as nx
import numpy as np
from typing import List, Tuple, Dict, Any
import math
import osmnx as ox
import requests
from geopy.distance import geodesic

class ClassicalOptimizer:
    """Classical route optimization using Dijkstra's algorithm and greedy nearest neighbor with real-world map data."""
    
    def __init__(self):
        self.earth_radius = 6371  # Earth's radius in kilometers
        self.road_graph = None  # Cache for OSM road network
        self.use_real_maps = True  # Toggle for real map data usage
    
    def haversine_distance(self, coord1: Tuple[float, float], coord2: Tuple[float, float]) -> float:
        """Calculate the Haversine distance between two coordinates."""
        lat1, lon1 = math.radians(coord1[0]), math.radians(coord1[1])
        lat2, lon2 = math.radians(coord2[0]), math.radians(coord2[1])
        
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        
        a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
        c = 2 * math.asin(math.sqrt(a))
        
        return self.earth_radius * c
    
    def get_real_world_graph(self, coordinates: List[Tuple[float, float]], distance: int = 2000) -> nx.MultiDiGraph:
        """Fetch real-world road network from OpenStreetMap."""
        try:
            # Calculate center point and create bounding box
            center_lat = sum(coord[0] for coord in coordinates) / len(coordinates)
            center_lon = sum(coord[1] for coord in coordinates) / len(coordinates)
            
            # Download road network from OSM
            graph = ox.graph_from_point(
                (center_lat, center_lon), 
                dist=distance, 
                network_type='drive',
                simplify=True
            )
            
            # Add speed and travel time attributes
            graph = ox.add_edge_speeds(graph)
            graph = ox.add_edge_travel_times(graph)
            
            return graph
        except Exception as e:
            print(f"Error fetching real-world map data: {e}")
            return None
    
    def calculate_real_distance_matrix(self, coordinates: List[Tuple[float, float]]) -> np.ndarray:
        """Calculate distance matrix using real road networks when possible."""
        n = len(coordinates)
        distance_matrix = np.zeros((n, n))
        
        # Try to use real map data
        if self.use_real_maps and self.road_graph is None:
            self.road_graph = self.get_real_world_graph(coordinates)
        
        for i in range(n):
            for j in range(n):
                if i != j:
                    if self.road_graph is not None:
                        # Use real road network for distance calculation
                        try:
                            # Find nearest nodes in the graph
                            orig_node = ox.nearest_nodes(self.road_graph, coordinates[i][1], coordinates[i][0])
                            dest_node = ox.nearest_nodes(self.road_graph, coordinates[j][1], coordinates[j][0])
                            
                            # Calculate shortest path
                            route = nx.shortest_path(self.road_graph, orig_node, dest_node, weight='length')
                            distance = nx.shortest_path_length(self.road_graph, orig_node, dest_node, weight='length') / 1000  # Convert to km
                            
                            distance_matrix[i][j] = distance
                        except:
                            # Fallback to haversine distance
                            distance_matrix[i][j] = self.haversine_distance(coordinates[i], coordinates[j])
                    else:
                        # Use haversine distance as fallback
                        distance_matrix[i][j] = self.haversine_distance(coordinates[i], coordinates[j])
        
        return distance_matrix
    
    def get_traffic_data(self, coordinates: List[Tuple[float, float]], time_of_day: str = "morning") -> List[float]:
        """Simulate traffic conditions based on time and location."""
        traffic_factors = []
        
        for coord in coordinates:
            # Simulate traffic based on location and time
            base_traffic = 1.0
            
            # Add time-of-day effects
            if time_of_day == "morning":
                base_traffic += 0.3  # Rush hour traffic
            elif time_of_day == "evening":
                base_traffic += 0.4  # Evening rush hour
            elif time_of_day == "night":
                base_traffic -= 0.2  # Light traffic
            
            # Add location-based effects (simulate city center vs suburbs)
            # For demo purposes, assume coordinates closer to NYC center have more traffic
            nyc_center = (40.7589, -73.9851)
            distance_to_center = geodesic(coord, nyc_center).kilometers
            
            if distance_to_center < 5:  # Within 5km of center
                base_traffic += 0.3
            elif distance_to_center < 10:  # 5-10km from center
                base_traffic += 0.1
            
            # Add some randomness for realistic variation
            import random
            base_traffic += random.uniform(-0.1, 0.1)
            
            traffic_factors.append(max(0.5, base_traffic))  # Ensure minimum factor of 0.5
        
        return traffic_factors
    
    def create_distance_matrix(self, coordinates: List[Tuple[float, float]]) -> np.ndarray:
        """Create a distance matrix for all coordinates."""
        n = len(coordinates)
        distance_matrix = np.zeros((n, n))
        
        for i in range(n):
            for j in range(n):
                if i != j:
                    distance_matrix[i][j] = self.haversine_distance(coordinates[i], coordinates[j])
        
        return distance_matrix
    
    def nearest_neighbor_tsp(self, distance_matrix: np.ndarray, start_index: int = 0) -> Tuple[List[int], float]:
        """Solve TSP using nearest neighbor heuristic."""
        n = len(distance_matrix)
        unvisited = set(range(n))
        current = start_index
        route = [current]
        unvisited.remove(current)
        total_distance = 0
        
        while unvisited:
            nearest = min(unvisited, key=lambda x: distance_matrix[current][x])
            total_distance += distance_matrix[current][nearest]
            route.append(nearest)
            current = nearest
            unvisited.remove(current)
        
        # Return to start
        total_distance += distance_matrix[current][start_index]
        route.append(start_index)
        
        return route, total_distance
    
    def dijkstra_shortest_path(self, graph: nx.Graph, start: int, end: int) -> Tuple[List[int], float]:
        """Find shortest path using Dijkstra's algorithm."""
        try:
            path = nx.shortest_path(graph, start, end, weight='weight')
            length = nx.shortest_path_length(graph, start, end, weight='weight')
            return path, length
        except nx.NetworkXNoPath:
            # If no path exists, return direct connection
            return [start, end], self.haversine_distance(
                (start, start), (end, end)  # This is a fallback, should use actual coordinates
            )
    
    def optimize_route(self, depot: Tuple[float, float], delivery_locations: List[Tuple[float, float]], 
                      vehicle_info: Dict[str, Any], max_time: float, traffic_factor: float) -> Dict[str, Any]:
        """
        Optimize delivery route using classical algorithms.
        
        Args:
            depot: Depot coordinates (lat, lon)
            delivery_locations: List of delivery coordinates
            vehicle_info: Vehicle information dictionary
            max_time: Maximum route time in hours
            traffic_factor: Traffic multiplication factor
            
        Returns:
            Dictionary with optimization results
        """
        # Combine depot and delivery locations
        all_coordinates = [depot] + delivery_locations
        
        # Create distance matrix using real-world data when possible
        if self.use_real_maps:
            distance_matrix = self.calculate_real_distance_matrix(all_coordinates)
        else:
            distance_matrix = self.create_distance_matrix(all_coordinates)
        
        # Get traffic data and apply realistic traffic factors
        traffic_factors = self.get_traffic_data(all_coordinates)
        for i in range(len(distance_matrix)):
            for j in range(len(distance_matrix[i])):
                if i != j:
                    # Apply average traffic factor between two points
                    avg_traffic = (traffic_factors[i] + traffic_factors[j]) / 2
                    distance_matrix[i][j] *= avg_traffic
        
        # Solve TSP using nearest neighbor
        route_indices, total_distance = self.nearest_neighbor_tsp(distance_matrix, start_index=0)
        
        # Convert indices back to coordinates
        route_coordinates = [all_coordinates[i] for i in route_indices]
        
        # Calculate metrics
        average_speed = 50  # km/h average speed
        total_time = total_distance / average_speed
        fuel_consumption = total_distance / vehicle_info['fuel_efficiency']
        fuel_cost = fuel_consumption * vehicle_info['fuel_cost_per_liter']
        
        # Enhanced constraint checking
        constraints_violated = []
        
        # Time constraint
        if total_time > max_time:
            constraints_violated.append(f"Time constraint violated: {total_time:.2f}h > {max_time}h")
            
        # Distance constraint  
        if total_distance > vehicle_info['max_distance']:
            constraints_violated.append(f"Distance constraint violated: {total_distance:.2f}km > {vehicle_info['max_distance']}km")
            
        # Fuel constraint
        if fuel_consumption > vehicle_info.get('fuel_tank_capacity', float('inf')):
            constraints_violated.append(f"Fuel constraint violated: {fuel_consumption:.2f}L > {vehicle_info.get('fuel_tank_capacity', 'unlimited')}L")
            
        # Calculate delivery time windows compliance (simplified simulation)
        delivery_compliance = self.check_delivery_windows(route_indices, total_time)
        if not delivery_compliance['all_windows_met']:
            constraints_violated.append(f"Delivery window violations: {delivery_compliance['violations']} locations")
        
        return {
            'route_order': route_indices,
            'route_coordinates': route_coordinates,
            'total_distance': total_distance,
            'total_time': total_time,
            'fuel_cost': fuel_cost,
            'fuel_consumption': fuel_consumption,
            'constraints_violated': constraints_violated,
            'optimization_method': 'Classical (Nearest Neighbor + Dijkstra)'
        }
    
    def improve_route_2opt(self, route: List[int], distance_matrix: np.ndarray) -> Tuple[List[int], float]:
        """Improve route using 2-opt local search."""
        best_route = route[:]
        best_distance = self.calculate_route_distance(best_route, distance_matrix)
        improved = True
        
        while improved:
            improved = False
            for i in range(1, len(route) - 2):
                for j in range(i + 1, len(route)):
                    if j - i == 1:
                        continue  # Skip adjacent edges
                    
                    # Create new route by reversing the segment
                    new_route = route[:]
                    new_route[i:j] = route[i:j][::-1]
                    
                    new_distance = self.calculate_route_distance(new_route, distance_matrix)
                    
                    if new_distance < best_distance:
                        best_route = new_route
                        best_distance = new_distance
                        route = new_route
                        improved = True
                        break
                
                if improved:
                    break
        
        return best_route, best_distance
    
    def calculate_route_distance(self, route: List[int], distance_matrix: np.ndarray) -> float:
        """Calculate total distance for a given route."""
        total_distance = 0
        for i in range(len(route) - 1):
            total_distance += distance_matrix[route[i]][route[i + 1]]
        return total_distance
    
    def check_delivery_windows(self, route_indices: List[int], total_time: float) -> Dict[str, Any]:
        """Check if delivery route meets time window constraints."""
        # Simplified time window validation
        # In a real system, this would integrate with actual delivery location data
        
        violations = 0
        current_time = 0  # Start at time 0 (depot departure)
        time_per_stop = total_time / max(1, len(route_indices) - 1)  # Average time per delivery
        
        for i, location_idx in enumerate(route_indices[1:-1], 1):  # Skip depot start and end
            current_time += time_per_stop
            
            # Simulate delivery windows (in real implementation, fetch from location data)
            # For demo: assume morning deliveries (9AM-5PM window)
            window_start = 9.0  # 9 AM
            window_end = 17.0   # 5 PM
            
            delivery_time = 9.0 + current_time  # Convert to clock time
            
            if delivery_time < window_start or delivery_time > window_end:
                violations += 1
        
        return {
            'all_windows_met': violations == 0,
            'violations': violations,
            'total_stops': len(route_indices) - 2  # Exclude depot start/end
        }
