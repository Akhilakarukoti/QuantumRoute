import pandas as pd
import os
from typing import Dict, Any, List
import csv

class DataManager:
    """Manage vehicle and delivery location data using CSV files."""
    
    def __init__(self):
        self.data_dir = "data"
        self.vehicles_file = os.path.join(self.data_dir, "vehicles.csv")
        self.locations_file = os.path.join(self.data_dir, "delivery_locations.csv")
        
        # Ensure data directory exists
        os.makedirs(self.data_dir, exist_ok=True)
        
        # Initialize files if they don't exist
        self._initialize_files()
    
    def _initialize_files(self):
        """Initialize CSV files with headers if they don't exist."""
        # Initialize vehicles file
        if not os.path.exists(self.vehicles_file):
            vehicles_columns = [
                'vehicle_id', 'capacity', 'fuel_efficiency', 'max_distance', 
                'vehicle_type', 'fuel_cost_per_liter'
            ]
            vehicles_df = pd.DataFrame(columns=vehicles_columns)
            vehicles_df.to_csv(self.vehicles_file, index=False)
        
        # Initialize locations file
        if not os.path.exists(self.locations_file):
            locations_columns = [
                'location_id', 'address', 'latitude', 'longitude', 'package_weight',
                'delivery_window_start', 'delivery_window_end', 'priority'
            ]
            locations_df = pd.DataFrame(columns=locations_columns)
            locations_df.to_csv(self.locations_file, index=False)
    
    def load_vehicles(self) -> pd.DataFrame:
        """Load vehicles data from CSV file."""
        try:
            df = pd.read_csv(self.vehicles_file)
            return df
        except Exception as e:
            print(f"Error loading vehicles: {e}")
            return pd.DataFrame()
    
    def load_delivery_locations(self) -> pd.DataFrame:
        """Load delivery locations data from CSV file."""
        try:
            df = pd.read_csv(self.locations_file)
            return df
        except Exception as e:
            print(f"Error loading delivery locations: {e}")
            return pd.DataFrame()
    
    def add_vehicle(self, vehicle_data: Dict[str, Any]) -> bool:
        """Add a new vehicle to the CSV file."""
        try:
            df = self.load_vehicles()
            new_vehicle_df = pd.DataFrame([vehicle_data])
            updated_df = pd.concat([df, new_vehicle_df], ignore_index=True)
            updated_df.to_csv(self.vehicles_file, index=False)
            return True
        except Exception as e:
            print(f"Error adding vehicle: {e}")
            return False
    
    def add_delivery_location(self, location_data: Dict[str, Any]) -> bool:
        """Add a new delivery location to the CSV file."""
        try:
            df = self.load_delivery_locations()
            new_location_df = pd.DataFrame([location_data])
            updated_df = pd.concat([df, new_location_df], ignore_index=True)
            updated_df.to_csv(self.locations_file, index=False)
            return True
        except Exception as e:
            print(f"Error adding delivery location: {e}")
            return False
    
    def delete_vehicle(self, vehicle_id: str) -> bool:
        """Delete a vehicle from the CSV file."""
        try:
            df = self.load_vehicles()
            updated_df = df[df['vehicle_id'] != vehicle_id]
            updated_df.to_csv(self.vehicles_file, index=False)
            return True
        except Exception as e:
            print(f"Error deleting vehicle: {e}")
            return False
    
    def delete_delivery_location(self, location_id: str) -> bool:
        """Delete a delivery location from the CSV file."""
        try:
            df = self.load_delivery_locations()
            updated_df = df[df['location_id'] != location_id]
            updated_df.to_csv(self.locations_file, index=False)
            return True
        except Exception as e:
            print(f"Error deleting delivery location: {e}")
            return False
    
    def update_vehicle(self, vehicle_id: str, updated_data: Dict[str, Any]) -> bool:
        """Update an existing vehicle in the CSV file."""
        try:
            df = self.load_vehicles()
            for key, value in updated_data.items():
                df.loc[df['vehicle_id'] == vehicle_id, key] = value
            df.to_csv(self.vehicles_file, index=False)
            return True
        except Exception as e:
            print(f"Error updating vehicle: {e}")
            return False
    
    def update_delivery_location(self, location_id: str, updated_data: Dict[str, Any]) -> bool:
        """Update an existing delivery location in the CSV file."""
        try:
            df = self.load_delivery_locations()
            for key, value in updated_data.items():
                df.loc[df['location_id'] == location_id, key] = value
            df.to_csv(self.locations_file, index=False)
            return True
        except Exception as e:
            print(f"Error updating delivery location: {e}")
            return False
    
    def get_vehicle_by_id(self, vehicle_id: str) -> Dict[str, Any]:
        """Get a specific vehicle by ID."""
        try:
            df = self.load_vehicles()
            vehicle_row = df[df['vehicle_id'] == vehicle_id]
            if not vehicle_row.empty:
                return vehicle_row.iloc[0].to_dict()
            return {}
        except Exception as e:
            print(f"Error getting vehicle: {e}")
            return {}
    
    def get_location_by_id(self, location_id: str) -> Dict[str, Any]:
        """Get a specific delivery location by ID."""
        try:
            df = self.load_delivery_locations()
            location_row = df[df['location_id'] == location_id]
            if not location_row.empty:
                return location_row.iloc[0].to_dict()
            return {}
        except Exception as e:
            print(f"Error getting delivery location: {e}")
            return {}
    
    def get_vehicles_by_criteria(self, criteria: Dict[str, Any]) -> pd.DataFrame:
        """Get vehicles that match specific criteria."""
        try:
            df = self.load_vehicles()
            for key, value in criteria.items():
                if key in df.columns:
                    df = df[df[key] == value]
            return df
        except Exception as e:
            print(f"Error filtering vehicles: {e}")
            return pd.DataFrame()
    
    def get_locations_by_criteria(self, criteria: Dict[str, Any]) -> pd.DataFrame:
        """Get delivery locations that match specific criteria."""
        try:
            df = self.load_delivery_locations()
            for key, value in criteria.items():
                if key in df.columns:
                    df = df[df[key] == value]
            return df
        except Exception as e:
            print(f"Error filtering delivery locations: {e}")
            return pd.DataFrame()
    
    def export_data(self, include_vehicles: bool = True, include_locations: bool = True) -> Dict[str, Any]:
        """Export all data as a dictionary."""
        export_data = {}
        
        if include_vehicles:
            vehicles_df = self.load_vehicles()
            export_data['vehicles'] = vehicles_df.to_dict('records')
        
        if include_locations:
            locations_df = self.load_delivery_locations()
            export_data['delivery_locations'] = locations_df.to_dict('records')
        
        return export_data
    
    def import_data(self, data: Dict[str, Any]) -> bool:
        """Import data from a dictionary."""
        try:
            if 'vehicles' in data:
                vehicles_df = pd.DataFrame(data['vehicles'])
                vehicles_df.to_csv(self.vehicles_file, index=False)
            
            if 'delivery_locations' in data:
                locations_df = pd.DataFrame(data['delivery_locations'])
                locations_df.to_csv(self.locations_file, index=False)
            
            return True
        except Exception as e:
            print(f"Error importing data: {e}")
            return False
    
    def validate_vehicle_data(self, vehicle_data: Dict[str, Any]) -> List[str]:
        """Validate vehicle data and return list of errors."""
        errors = []
        
        required_fields = ['vehicle_id', 'capacity', 'fuel_efficiency', 'max_distance', 'vehicle_type', 'fuel_cost_per_liter']
        for field in required_fields:
            if field not in vehicle_data or vehicle_data[field] is None:
                errors.append(f"Missing required field: {field}")
        
        # Check for numeric fields
        numeric_fields = ['capacity', 'fuel_efficiency', 'max_distance', 'fuel_cost_per_liter']
        for field in numeric_fields:
            if field in vehicle_data:
                try:
                    float(vehicle_data[field])
                    if float(vehicle_data[field]) <= 0:
                        errors.append(f"{field} must be positive")
                except ValueError:
                    errors.append(f"{field} must be a number")
        
        return errors
    
    def validate_location_data(self, location_data: Dict[str, Any]) -> List[str]:
        """Validate delivery location data and return list of errors."""
        errors = []
        
        required_fields = ['location_id', 'address', 'latitude', 'longitude', 'package_weight']
        for field in required_fields:
            if field not in location_data or location_data[field] is None:
                errors.append(f"Missing required field: {field}")
        
        # Check latitude and longitude ranges
        if 'latitude' in location_data:
            try:
                lat = float(location_data['latitude'])
                if not -90 <= lat <= 90:
                    errors.append("Latitude must be between -90 and 90")
            except ValueError:
                errors.append("Latitude must be a number")
        
        if 'longitude' in location_data:
            try:
                lon = float(location_data['longitude'])
                if not -180 <= lon <= 180:
                    errors.append("Longitude must be between -180 and 180")
            except ValueError:
                errors.append("Longitude must be a number")
        
        # Check package weight
        if 'package_weight' in location_data:
            try:
                weight = float(location_data['package_weight'])
                if weight <= 0:
                    errors.append("Package weight must be positive")
            except ValueError:
                errors.append("Package weight must be a number")
        
        return errors
