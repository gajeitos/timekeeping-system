import pytest
from app.services.geolocation_service import GeolocationService


class TestGeolocationService:
    """Test cases for geolocation service"""
    
    def test_haversine_distance_same_point(self):
        """Test distance between same point is 0"""
        distance = GeolocationService.haversine_distance(
            40.7128, -74.0060,  # New York
            40.7128, -74.0060   # Same location
        )
        assert distance == 0.0
    
    def test_haversine_distance_known_distance(self):
        """Test distance between known points"""
        # Distance between New York and Los Angeles is ~3936 km
        distance = GeolocationService.haversine_distance(
            40.7128, -74.0060,   # New York
            34.0522, -118.2437   # Los Angeles
        )
        # Allow 1% margin of error
        assert 3900000 < distance < 3970000
    
    def test_haversine_distance_short_distance(self):
        """Test short distance calculation"""
        # Two points about 100 meters apart
        distance = GeolocationService.haversine_distance(
            40.7128, -74.0060,
            40.7138, -74.0060  # About 0.001 degrees apart
        )
        # Should be roughly 111 meters (0.001 degrees latitude)
        assert 100 < distance < 120
    
    def test_validate_location_within_radius(self):
        """Test location validation when user is within radius"""
        is_valid, distance = GeolocationService.validate_location(
            user_lat=40.7128,
            user_lon=-74.0060,
            location_lat=40.7130,  # Very close
            location_lon=-74.0060,
            allowed_radius=50
        )
        assert is_valid is True
        assert distance < 50
    
    def test_validate_location_outside_radius(self):
        """Test location validation when user is outside radius"""
        is_valid, distance = GeolocationService.validate_location(
            user_lat=40.7128,
            user_lon=-74.0060,
            location_lat=40.7228,  # About 1km away
            location_lon=-74.0060,
            allowed_radius=50
        )
        assert is_valid is False
        assert distance > 50
    
    def test_validate_location_with_grace_period(self):
        """Test that grace period is applied"""
        # User is 60 meters away, radius is 50m, grace is 20m
        # Should be valid because 60 < (50 + 20)
        is_valid, distance = GeolocationService.validate_location(
            user_lat=40.7128,
            user_lon=-74.0060,
            location_lat=40.7134,  # ~66 meters
            location_lon=-74.0060,
            allowed_radius=50
        )
        # With grace period of 20m, should be valid
        assert is_valid is True
    
    def test_validate_coordinates_valid(self):
        """Test coordinate validation with valid coordinates"""
        assert GeolocationService.validate_coordinates(40.7128, -74.0060) is True
        assert GeolocationService.validate_coordinates(0, 0) is True
        assert GeolocationService.validate_coordinates(90, 180) is True
        assert GeolocationService.validate_coordinates(-90, -180) is True
    
    def test_validate_coordinates_invalid_latitude(self):
        """Test coordinate validation with invalid latitude"""
        assert GeolocationService.validate_coordinates(91, 0) is False
        assert GeolocationService.validate_coordinates(-91, 0) is False
        assert GeolocationService.validate_coordinates(100, 0) is False
    
    def test_validate_coordinates_invalid_longitude(self):
        """Test coordinate validation with invalid longitude"""
        assert GeolocationService.validate_coordinates(0, 181) is False
        assert GeolocationService.validate_coordinates(0, -181) is False
        assert GeolocationService.validate_coordinates(0, 200) is False
    
    def test_haversine_across_equator(self):
        """Test distance calculation across equator"""
        distance = GeolocationService.haversine_distance(
            10.0, 0.0,   # Northern hemisphere
            -10.0, 0.0   # Southern hemisphere
        )
        # Should be about 2222 km (20 degrees latitude)
        assert 2200000 < distance < 2250000
    
    def test_haversine_across_prime_meridian(self):
        """Test distance calculation across prime meridian"""
        distance = GeolocationService.haversine_distance(
            0.0, -10.0,  # West of prime meridian
            0.0, 10.0    # East of prime meridian
        )
        # Should be about 2222 km (20 degrees longitude at equator)
        assert 2200000 < distance < 2250000


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
