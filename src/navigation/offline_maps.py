"""
Offline Map System using OpenStreetMap (OSM)
Provides location services, POI search, and routing without internet
"""
import json
import math
from pathlib import Path
from typing import List, Dict, Tuple, Optional
import overpy  # For querying OSM data
from geopy.distance import geodesic
from ..utils.logger import get_logger

logger = get_logger(__name__)


class OfflineMapSystem:
    """Offline map system using cached OSM data"""
    
    def __init__(self, cache_dir: str = "maps/cache"):
        """
        Initialize offline map system
        
        Args:
            cache_dir: Directory to store cached map data
        """
        logger.info("Initializing offline map system...")
        
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        
        # Current location (updated by GPS/mock)
        self.current_location = None  # (lat, lon)
        
        # POI categories mapping
        self.poi_categories = {
            'gas station': ['fuel', 'gas_station'],
            'restaurant': ['restaurant', 'fast_food', 'cafe'],
            'hospital': ['hospital', 'clinic', 'doctors'],
            'police': ['police', 'police_station'],
            'parking': ['parking', 'parking_space'],
            'hotel': ['hotel', 'motel', 'guest_house'],
            'bank': ['bank', 'atm'],
            'pharmacy': ['pharmacy', 'chemist'],
            'supermarket': ['supermarket', 'grocery'],
            'mall': ['mall', 'shopping_centre']
        }
        
        logger.info("✅ Offline map system initialized")
        logger.info(f"   Cache directory: {self.cache_dir}")
    
    def set_current_location(self, lat: float, lon: float):
        """
        Update current location
        
        Args:
            lat: Latitude
            lon: Longitude
        """
        self.current_location = (lat, lon)
        logger.debug(f"Location updated: {lat:.6f}, {lon:.6f}")
    
    def find_nearest_poi(self, query: str, radius_km: float = 5.0) -> Optional[Dict]:
        """
        Find nearest point of interest
        
        Args:
            query: Search query (e.g., "gas station", "restaurant")
            radius_km: Search radius in kilometers
            
        Returns:
            Dict with POI info or None if not found
        """
        if not self.current_location:
            logger.warning("Current location not set")
            return None
        
        logger.info(f"Searching for nearest '{query}' within {radius_km}km")
        
        # Normalize query
        query_lower = query.lower()
        
        # Map to OSM tags
        osm_tags = []
        for category, tags in self.poi_categories.items():
            if category in query_lower or any(tag in query_lower for tag in tags):
                osm_tags.extend(tags)
        
        if not osm_tags:
            # Default to searching the query directly
            osm_tags = [query_lower.replace(' ', '_')]
        
        # Check cache first
        cache_key = f"{query_lower}_{self.current_location[0]:.4f}_{self.current_location[1]:.4f}"
        cached_result = self._load_from_cache(cache_key)
        if cached_result:
            logger.info(f"Found in cache: {cached_result['name']}")
            return cached_result
        
        # Search OSM data (would need pre-downloaded data for true offline)
        # For now, return mock data based on common patterns
        nearest = self._search_cached_osm_data(osm_tags, radius_km)
        
        if nearest:
            self._save_to_cache(cache_key, nearest)
            logger.info(f"Found: {nearest['name']} ({nearest['distance_km']:.2f}km away)")
            return nearest
        
        logger.warning(f"No '{query}' found within {radius_km}km")
        return None
    
    def get_directions_summary(self, destination: str) -> Optional[str]:
        """
        Get simple directions to a destination
        
        Args:
            destination: Destination query
            
        Returns:
            Directions summary string
        """
        poi = self.find_nearest_poi(destination)
        
        if not poi:
            return None
        
        # Calculate bearing
        bearing = self._calculate_bearing(
            self.current_location,
            (poi['lat'], poi['lon'])
        )
        
        direction = self._bearing_to_direction(bearing)
        
        summary = (
            f"{poi['name']} is {poi['distance_km']:.1f}km {direction}. "
            f"Head {direction} on {poi.get('street', 'main road')}."
        )
        
        return summary
    
    def check_route_ahead(self, distance_km: float = 2.0) -> Dict:
        """
        Check for issues on route ahead (traffic, hazards, etc.)
        This will integrate with P2P gossip network
        
        Args:
            distance_km: How far ahead to check
            
        Returns:
            Dict with route info
        """
        if not self.current_location:
            return {'status': 'unknown', 'alerts': []}
        
        # This will query the P2P network for shared alerts
        # For now, return basic structure
        route_info = {
            'status': 'clear',
            'alerts': [],
            'suggested_route': 'continue_straight',
            'distance_checked_km': distance_km
        }
        
        logger.debug(f"Route ahead: {route_info['status']}")
        return route_info
    
    def _search_cached_osm_data(self, tags: List[str], radius_km: float) -> Optional[Dict]:
        """
        Search cached OSM data for POIs
        In production, this would query a local OSM database (like osm2pgsql)
        
        Args:
            tags: OSM tags to search for
            radius_km: Search radius
            
        Returns:
            Nearest POI or None
        """
        # Mock implementation - in production, query local OSM database
        # For demo purposes, return realistic mock data
        
        if not self.current_location:
            return None
        
        # Simulate finding a POI
        mock_pois = {
            'fuel': {
                'name': 'Shell Gas Station',
                'lat': self.current_location[0] + 0.01,
                'lon': self.current_location[1] + 0.01,
                'street': 'Main Street',
                'type': 'fuel'
            },
            'restaurant': {
                'name': 'Local Restaurant',
                'lat': self.current_location[0] + 0.008,
                'lon': self.current_location[1] - 0.005,
                'street': 'Oak Avenue',
                'type': 'restaurant'
            },
            'hospital': {
                'name': 'City Hospital',
                'lat': self.current_location[0] - 0.02,
                'lon': self.current_location[1] + 0.015,
                'street': 'Hospital Drive',
                'type': 'hospital'
            }
        }
        
        # Find best match
        for tag in tags:
            if tag in mock_pois:
                poi = mock_pois[tag].copy()
                
                # Calculate distance
                distance = geodesic(
                    self.current_location,
                    (poi['lat'], poi['lon'])
                ).kilometers
                
                if distance <= radius_km:
                    poi['distance_km'] = distance
                    return poi
        
        return None
    
    def _calculate_bearing(self, point1: Tuple[float, float], 
                          point2: Tuple[float, float]) -> float:
        """
        Calculate bearing between two points
        
        Args:
            point1: (lat, lon) of first point
            point2: (lat, lon) of second point
            
        Returns:
            Bearing in degrees (0-360)
        """
        lat1, lon1 = math.radians(point1[0]), math.radians(point1[1])
        lat2, lon2 = math.radians(point2[0]), math.radians(point2[1])
        
        dlon = lon2 - lon1
        
        x = math.sin(dlon) * math.cos(lat2)
        y = math.cos(lat1) * math.sin(lat2) - (
            math.sin(lat1) * math.cos(lat2) * math.cos(dlon)
        )
        
        bearing = math.atan2(x, y)
        bearing = math.degrees(bearing)
        bearing = (bearing + 360) % 360
        
        return bearing
    
    def _bearing_to_direction(self, bearing: float) -> str:
        """Convert bearing to compass direction"""
        directions = [
            "north", "northeast", "east", "southeast",
            "south", "southwest", "west", "northwest"
        ]
        index = round(bearing / 45) % 8
        return directions[index]
    
    def _load_from_cache(self, key: str) -> Optional[Dict]:
        """Load result from cache"""
        cache_file = self.cache_dir / f"{key}.json"
        
        if cache_file.exists():
            try:
                with open(cache_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                logger.debug(f"Cache read error: {e}")
        
        return None
    
    def _save_to_cache(self, key: str, data: Dict):
        """Save result to cache"""
        cache_file = self.cache_dir / f"{key}.json"
        
        try:
            with open(cache_file, 'w') as f:
                json.dump(data, f)
        except Exception as e:
            logger.debug(f"Cache write error: {e}")