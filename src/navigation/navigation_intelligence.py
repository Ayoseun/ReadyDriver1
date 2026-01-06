"""
Navigation Intelligence - Integrates AI, Maps, and P2P Network
Provides intelligent navigation and traffic awareness
"""
from typing import Optional, Dict, List
from ..utils.logger import get_logger

logger = get_logger(__name__)


class NavigationIntelligence:
    """
    Intelligent navigation system that combines:
    - Offline maps (OSM)
    - P2P gossip network (real-time alerts)
    - AI brain (natural language queries)
    """
    
    def __init__(self, map_system, p2p_network, ai_brain):
        """
        Initialize navigation intelligence
        
        Args:
            map_system: OfflineMapSystem instance
            p2p_network: P2PGossipNetwork instance
            ai_brain: ReadyDriver1Brain instance
        """
        logger.info("Initializing navigation intelligence...")
        
        self.maps = map_system
        self.p2p = p2p_network
        self.ai = ai_brain
        
        # Register P2P message handlers
        self._register_p2p_handlers()
        
        logger.info("✅ Navigation intelligence ready")
    
    def _register_p2p_handlers(self):
        """Register handlers for P2P messages"""
        self.p2p.register_handler('traffic', self._handle_traffic_alert)
        self.p2p.register_handler('hazard', self._handle_hazard_alert)
        self.p2p.register_handler('police', self._handle_police_alert)
    
    def _handle_traffic_alert(self, message):
        """Handle traffic alert from network"""
        logger.info(f"⚠️  Traffic alert: {message.data.get('description', 'Unknown')}")
        # Could trigger voice notification via TTS
    
    def _handle_hazard_alert(self, message):
        """Handle hazard alert from network"""
        logger.info(f"⚠️  Hazard alert: {message.data.get('description', 'Unknown')}")
    
    def _handle_police_alert(self, message):
        """Handle police alert from network"""
        logger.info(f"👮 Police alert: {message.data.get('description', 'Unknown')}")
    
    def process_navigation_query(self, query: str, current_location: tuple) -> str:
        """
        Process natural language navigation query
        
        Args:
            query: User's navigation query
            current_location: (lat, lon) tuple
            
        Returns:
            AI response with navigation info
        """
        query_lower = query.lower()
        
        # Update map system location
        self.maps.set_current_location(*current_location)
        
        # Extract location type from query
        location_type = self._extract_location_type(query_lower)
        
        if location_type:
            # Search for nearest POI
            poi = self.maps.find_nearest_poi(location_type)
            
            if poi:
                # Get directions
                directions = self.maps.get_directions_summary(location_type)
                
                # Check P2P network for alerts on route
                alerts = self.p2p.get_nearby_alerts(
                    poi['lat'], poi['lon'], radius_km=2.0
                )
                
                # Build context for AI
                context = {
                    'poi_found': True,
                    'poi_name': poi['name'],
                    'distance': f"{poi['distance_km']:.1f}km",
                    'directions': directions,
                    'alerts': [
                        {
                            'type': alert.type,
                            'description': alert.data.get('description', '')
                        }
                        for alert in alerts
                    ]
                }
                
                # Let AI formulate natural response
                ai_prompt = f"""User asked: "{query}"
                
Found: {poi['name']} ({poi['distance_km']:.1f}km away)
Directions: {directions}
Alerts on route: {len(alerts)} {"alert" if len(alerts) == 1 else "alerts"}

Give a natural, helpful response (1-2 sentences)."""
                
                return self.ai._ask_ollama(ai_prompt)
            else:
                return f"Sorry, I couldn't find any {location_type} nearby."
        
        # General navigation query - let AI handle
        return self.ai.process_message(query)
    
    def check_route_ahead(self, current_location: tuple, 
                         distance_km: float = 2.0) -> Dict:
        """
        Check route ahead for issues
        
        Args:
            current_location: (lat, lon)
            distance_km: How far ahead to check
            
        Returns:
            Route status dict
        """
        lat, lon = current_location
        
        # Get alerts from P2P network
        alerts = self.p2p.get_nearby_alerts(lat, lon, distance_km)
        
        # Categorize alerts
        traffic_alerts = [a for a in alerts if a.type == 'traffic']
        hazard_alerts = [a for a in alerts if a.type == 'hazard']
        police_alerts = [a for a in alerts if a.type == 'police']
        
        status = 'clear'
        if traffic_alerts:
            status = 'traffic'
        elif hazard_alerts:
            status = 'hazard'
        
        return {
            'status': status,
            'traffic_count': len(traffic_alerts),
            'hazard_count': len(hazard_alerts),
            'police_count': len(police_alerts),
            'alerts': alerts,
            'distance_checked_km': distance_km
        }
    
    def get_route_status_summary(self, current_location: tuple) -> str:
        """
        Get natural language summary of route ahead
        
        Args:
            current_location: (lat, lon)
            
        Returns:
            Summary string
        """
        route_info = self.check_route_ahead(current_location)
        
        if route_info['status'] == 'clear':
            return "Route ahead looks clear."
        
        summaries = []
        
        if route_info['traffic_count'] > 0:
            summaries.append(f"{route_info['traffic_count']} traffic alert(s)")
        
        if route_info['hazard_count'] > 0:
            summaries.append(f"{route_info['hazard_count']} hazard(s)")
        
        if route_info['police_count'] > 0:
            summaries.append(f"{route_info['police_count']} police presence")
        
        return f"Warning: {', '.join(summaries)} ahead."
    
    def report_incident(self, incident_type: str, current_location: tuple, 
                       description: str):
        """
        Report an incident to the P2P network
        
        Args:
            incident_type: Type of incident (traffic, hazard, police)
            current_location: (lat, lon)
            description: Description of incident
        """
        lat, lon = current_location
        
        self.p2p.broadcast_alert(
            alert_type=incident_type,
            lat=lat,
            lon=lon,
            data={
                'description': description,
                'reported_by': self.p2p.copilot_id
            },
            ttl=5  # Propagate through network
        )
        
        logger.info(f"📡 Reported {incident_type}: {description}")
    
    def broadcast_location_update(self, lat: float, lon: float, 
                                 speed: float, heading: float):
        """
        Broadcast location update to P2P network
        
        Args:
            lat: Latitude
            lon: Longitude
            speed: Speed in km/h
            heading: Heading in degrees
        """
        self.p2p.broadcast_location(lat, lon, speed, heading)
    
    def get_peer_count(self) -> int:
        """Get number of active peers in network"""
        return len(self.p2p.get_active_peers())
    
    def _extract_location_type(self, query: str) -> Optional[str]:
        """
        Extract location type from natural language query
        
        Args:
            query: User query
            
        Returns:
            Location type or None
        """
        # Patterns for location queries
        patterns = {
            'gas station': ['gas', 'fuel', 'petrol'],
            'restaurant': ['restaurant', 'food', 'eat', 'dine'],
            'hospital': ['hospital', 'clinic', 'doctor', 'medical'],
            'police': ['police', 'cop'],
            'parking': ['parking', 'park'],
            'hotel': ['hotel', 'motel', 'stay'],
            'bank': ['bank', 'atm', 'cash'],
            'pharmacy': ['pharmacy', 'drug store', 'medicine'],
            'supermarket': ['supermarket', 'grocery', 'store']
        }
        
        for location_type, keywords in patterns.items():
            if any(keyword in query for keyword in keywords):
                return location_type
        
        return None