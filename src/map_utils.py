import folium
import numpy as np
from typing import List, Tuple, Dict, Any
import random

class MapUtils:
    """Utilities for map visualization and geographic calculations."""
    
    def __init__(self):
        self.default_center = (40.7589, -73.9851)  # NYC coordinates
        self.map_styles = {
            'OpenStreetMap': None,
            'CartoDB positron': 'CartoDB positron',
            'CartoDB dark_matter': 'CartoDB dark_matter',
            'Stamen Terrain': 'Stamen Terrain',
            'Stamen Toner': 'Stamen Toner'
        }
    
    def create_base_map(self, center: Tuple[float, float] | None = None, zoom: int = 12, 
                       style: str = 'OpenStreetMap') -> folium.Map:
        """Create a base folium map."""
        if center is None:
            center = self.default_center
        
        m = folium.Map(
            location=center,
            zoom_start=zoom,
            tiles='OpenStreetMap' if style == 'OpenStreetMap' else None
        )
        
        if style != 'OpenStreetMap' and style in self.map_styles:
            folium.TileLayer(self.map_styles[style]).add_to(m)
        
        return m
    
    def add_route_to_map(self, m: folium.Map, coordinates: List[Tuple[float, float]], 
                        color: str = 'blue', weight: int = 4, opacity: float = 0.8,
                        popup_text: str = "Route", dash_array: str | None = None) -> folium.Map:
        """Add a route line to the map."""
        folium.PolyLine(
            coordinates,
            color=color,
            weight=weight,
            opacity=opacity,
            popup=popup_text,
            dash_array=dash_array
        ).add_to(m)
        
        return m
    
    def add_markers_to_map(self, m: folium.Map, coordinates: List[Tuple[float, float]], 
                          labels: List[str] | None = None, colors: List[str] | None = None,
                          icons: List[str] | None = None) -> folium.Map:
        """Add markers to the map."""
        if labels is None:
            labels = [f"Location {i+1}" for i in range(len(coordinates))]
        if colors is None:
            colors = ['blue'] * len(coordinates)
        if icons is None:
            icons = ['circle'] * len(coordinates)
        
        for i, (coord, label, color, icon) in enumerate(zip(coordinates, labels, colors, icons)):
            if i == 0:  # First point is depot
                folium.Marker(
                    coord,
                    popup=f"Depot - {label}",
                    icon=folium.Icon(color='green', icon='home')
                ).add_to(m)
            else:
                folium.Marker(
                    coord,
                    popup=label,
                    icon=folium.Icon(color=color, icon=icon)
                ).add_to(m)
        
        return m
    
    def add_delivery_heatmap(self, m: folium.Map, coordinates: List[Tuple[float, float]], 
                           weights: List[float] | None = None) -> folium.Map:
        """Add a heatmap of delivery density."""
        try:
            from folium.plugins import HeatMap
            
            if weights is None:
                weights = [1.0] * len(coordinates)
            
            heat_data = [[coord[0], coord[1], weight] for coord, weight in zip(coordinates, weights)]
            HeatMap(heat_data).add_to(m)
        except ImportError:
            # Fallback to circle markers if HeatMap is not available
            for coord, weight in zip(coordinates, weights or [1.0] * len(coordinates)):
                folium.CircleMarker(
                    coord,
                    radius=weight * 10,
                    popup=f"Delivery density: {weight}",
                    color='red',
                    fill=True,
                    opacity=0.6
                ).add_to(m)
        
        return m
    
    def calculate_map_bounds(self, coordinates: List[Tuple[float, float]]) -> Dict[str, float]:
        """Calculate the bounds for a list of coordinates."""
        if not coordinates:
            return {
                'min_lat': self.default_center[0] - 0.01,
                'max_lat': self.default_center[0] + 0.01,
                'min_lon': self.default_center[1] - 0.01,
                'max_lon': self.default_center[1] + 0.01
            }
        
        lats = [coord[0] for coord in coordinates]
        lons = [coord[1] for coord in coordinates]
        
        return {
            'min_lat': min(lats),
            'max_lat': max(lats),
            'min_lon': min(lons),
            'max_lon': max(lons)
        }
    
    def fit_map_to_bounds(self, m: folium.Map, coordinates: List[Tuple[float, float]]) -> folium.Map:
        """Fit the map view to show all coordinates."""
        if coordinates:
            bounds = self.calculate_map_bounds(coordinates)
            m.fit_bounds([
                [bounds['min_lat'], bounds['min_lon']],
                [bounds['max_lat'], bounds['max_lon']]
            ])
        
        return m
    
    def add_traffic_layer(self, m: folium.Map, coordinates: List[Tuple[float, float]], 
                         traffic_levels: List[float] | None = None) -> folium.Map:
        """Add traffic visualization to the map."""
        if traffic_levels is None:
            traffic_levels = [random.uniform(0.5, 1.5) for _ in coordinates]
        
        # Create traffic visualization using colored circles
        for coord, traffic in zip(coordinates, traffic_levels):
            if traffic < 0.8:
                color = 'green'
                traffic_text = 'Light Traffic'
            elif traffic < 1.2:
                color = 'orange'
                traffic_text = 'Moderate Traffic'
            else:
                color = 'red'
                traffic_text = 'Heavy Traffic'
            
            folium.CircleMarker(
                coord,
                radius=8,
                popup=f"{traffic_text} (Factor: {traffic:.1f})",
                color=color,
                fill=True,
                opacity=0.7
            ).add_to(m)
        
        return m
    
    def add_route_comparison(self, m: folium.Map, classical_route: List[Tuple[float, float]], 
                           quantum_route: List[Tuple[float, float]]) -> folium.Map:
        """Add both classical and quantum routes to the map for comparison."""
        # Add classical route
        self.add_route_to_map(
            m, classical_route, 
            color='blue', 
            weight=4, 
            opacity=0.8, 
            popup_text="Classical Route"
        )
        
        # Add quantum route with dashed line
        self.add_route_to_map(
            m, quantum_route, 
            color='red', 
            weight=4, 
            opacity=0.8, 
            popup_text="Quantum Route",
            dash_array='10, 5'
        )
        
        # Add legend
        legend_html = '''
        <div style="position: fixed; 
                    bottom: 50px; left: 50px; width: 150px; height: 90px; 
                    background-color: white; border:2px solid grey; z-index:9999; 
                    font-size:14px; padding: 10px">
        <p><b>Route Comparison</b></p>
        <p><i class="fa fa-minus" style="color:blue"></i> Classical Route</p>
        <p><i class="fa fa-minus" style="color:red"></i> Quantum Route</p>
        </div>
        '''
        m.get_root().add_child(folium.Element(legend_html))
        
        return m
    
    def generate_sample_coordinates(self, center: Tuple[float, float], 
                                   num_points: int = 10, radius: float = 0.05) -> List[Tuple[float, float]]:
        """Generate sample coordinates around a center point for testing."""
        coordinates = [center]  # Start with depot
        
        for _ in range(num_points - 1):
            # Generate random coordinates within radius
            lat_offset = random.uniform(-radius, radius)
            lon_offset = random.uniform(-radius, radius)
            
            new_coord = (
                center[0] + lat_offset,
                center[1] + lon_offset
            )
            coordinates.append(new_coord)
        
        return coordinates
    
    def export_map_data(self, coordinates: List[Tuple[float, float]], 
                       route_order: List[int] | None = None) -> Dict[str, Any]:
        """Export map data for external use."""
        if route_order is None:
            route_order = list(range(len(coordinates)))
        
        return {
            'coordinates': coordinates,
            'route_order': route_order,
            'bounds': self.calculate_map_bounds(coordinates),
            'center': self.calculate_center(coordinates)
        }
    
    def calculate_center(self, coordinates: List[Tuple[float, float]]) -> Tuple[float, float]:
        """Calculate the center point of a list of coordinates."""
        if not coordinates:
            return self.default_center
        
        avg_lat = sum(coord[0] for coord in coordinates) / len(coordinates)
        avg_lon = sum(coord[1] for coord in coordinates) / len(coordinates)
        
        return (avg_lat, avg_lon)
