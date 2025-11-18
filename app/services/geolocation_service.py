import math
from typing import Tuple
from app.config import settings


class GeolocationService:
    """Service for geolocation validation using Haversine formula"""
    
    EARTH_RADIUS_METERS = 6371000  # Earth's radius in meters
    
    @staticmethod
    def haversine_distance(
        lat1: float, 
        lon1: float, 
        lat2: float, 
        lon2: float
    ) -> float:
        """
        Calculate the great circle distance between two points 
        on the earth (specified in decimal degrees).
        Returns distance in meters.
        
        Formula: 
        a = sin²(Δφ/2) + cos φ1 ⋅ cos φ2 ⋅ sin²(Δλ/2)
        c = 2 ⋅ atan2(√a, √(1−a))
        d = R ⋅ c
        
        where φ is latitude, λ is longitude, R is earth's radius
        """
        # Convert decimal degrees to radians
        lat1_rad = math.radians(lat1)
        lon1_rad = math.radians(lon1)
        lat2_rad = math.radians(lat2)
        lon2_rad = math.radians(lon2)
        
        # Calculate differences
        delta_lat = lat2_rad - lat1_rad
        delta_lon = lon2_rad - lon1_rad
        
        # Haversine formula
        a = (math.sin(delta_lat / 2) ** 2 + 
             math.cos(lat1_rad) * math.cos(lat2_rad) * 
             math.sin(delta_lon / 2) ** 2)
        
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
        
        # Distance in meters
        distance = GeolocationService.EARTH_RADIUS_METERS * c
        
        return distance
    
    @staticmethod
    def validate_location(
        user_lat: float,
        user_lon: float,
        location_lat: float,
        location_lon: float,
        allowed_radius: int
    ) -> Tuple[bool, float]:
        """
        Validate if user is within allowed radius of location.
        
        Args:
            user_lat: User's latitude
            user_lon: User's longitude
            location_lat: Location's latitude
            location_lon: Location's longitude
            allowed_radius: Allowed radius in meters
            
        Returns:
            Tuple of (is_valid, actual_distance)
        """
        # Calculate distance
        distance = GeolocationService.haversine_distance(
            user_lat, user_lon, location_lat, location_lon
        )
        
        # Add grace period for GPS accuracy
        effective_radius = allowed_radius + settings.GPS_ACCURACY_GRACE_METERS
        
        # Check if within radius
        is_valid = distance <= effective_radius
        
        return is_valid, distance
    
    @staticmethod
    def validate_coordinates(lat: float, lon: float) -> bool:
        """
        Validate that coordinates are within valid ranges.
        Latitude: -90 to 90
        Longitude: -180 to 180
        """
        return -90 <= lat <= 90 and -180 <= lon <= 180
