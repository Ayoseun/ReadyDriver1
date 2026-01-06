"""
Blockchain-Style P2P Network with Network Consensus
Implements network groups, chain reorganization, and data preservation
"""
import socket
import json
import time
import threading
import hashlib
from typing import Dict, List, Set, Optional, Tuple
from dataclasses import dataclass, asdict, field
from datetime import datetime
import struct
from geopy.distance import geodesic
from ..utils.logger import get_logger

logger = get_logger(__name__)


@dataclass
class NetworkChainState:
    """Represents the state of a network group (like a blockchain)"""
    network_id: str              # Unique network identifier
    genesis_timestamp: float     # When network was formed
    peer_count: int              # Number of peers in network
    block_height: int            # Number of messages/blocks
    latest_hash: str             # Hash of latest state
    peers: Set[str] = field(default_factory=set)  # Peer IDs in network
    
    def to_dict(self) -> Dict:
        data = asdict(self)
        data['peers'] = list(self.peers)
        return data
    
    @staticmethod
    def from_dict(data: Dict) -> 'NetworkChainState':
        data['peers'] = set(data.get('peers', []))
        return NetworkChainState(**data)
    
    def calculate_hash(self) -> str:
        """Calculate hash of network state"""
        data = f"{self.network_id}{self.genesis_timestamp}{self.peer_count}{self.block_height}"
        return hashlib.sha256(data.encode()).hexdigest()[:16]


@dataclass
class GossipMessage:
    """Enhanced message with blockchain-like properties"""
    id: str                      # Unique message ID
    type: str                    # Message type
    sender_id: str               # Sender's unique ID
    timestamp: float             # Unix timestamp
    lat: float                   # Latitude
    lon: float                   # Longitude
    data: Dict                   # Additional data
    ttl: int = 5                # Time-to-live
    network_id: str = ""        # Which network this belongs to
    block_height: int = 0       # Position in chain
    previous_hash: str = ""     # Previous message hash (blockchain style)
    
    def to_dict(self) -> Dict:
        return asdict(self)
    
    @staticmethod
    def from_dict(data: Dict) -> 'GossipMessage':
        return GossipMessage(**data)
    
    def calculate_hash(self) -> str:
        """Calculate hash of message (like blockchain block hash)"""
        data = f"{self.id}{self.sender_id}{self.timestamp}{self.lat}{self.lon}"
        return hashlib.sha256(data.encode()).hexdigest()[:16]


class BlockchainStyleP2PNetwork:
    """
    P2P Network with blockchain-style consensus
    Features:
    - Network groups (like blockchain nodes)
    - Longest chain rule (largest network wins)
    - Chain reorganization (merge networks, preserve unique data)
    - Orphan block handling (keep unique data from smaller networks)
    """
    
    def __init__(self, copilot_id: str, port: int = 5353,
                 multicast_group: str = '224.0.0.251'):
        """Initialize blockchain-style P2P network"""
        logger.info("Initializing blockchain-style P2P network...")
        
        self.copilot_id = copilot_id
        self.port = port
        self.multicast_group = multicast_group
        
        # Network state
        self.current_network = self._create_network()
        self.known_networks: Dict[str, NetworkChainState] = {}
        self.peers: Dict[str, float] = {}  # peer_id -> last_seen
        
        # Message chain (blockchain-like)
        self.message_chain: List[GossipMessage] = []  # Ordered chain of messages
        self.messages_by_id: Dict[str, GossipMessage] = {}  # Quick lookup
        self.messages_seen: Set[str] = set()
        
        # Orphaned data (from abandoned networks)
        self.orphaned_messages: List[GossipMessage] = []
        
        # Network discovery
        self.last_network_broadcast = 0
        self.network_broadcast_interval = 5  # Broadcast network state every 5s
        
        # Callbacks
        self.message_handlers = {}
        self.network_merge_callback = None
        
        # Sockets
        self.sock = None
        self.running = False
        self.listen_thread = None
        self.consensus_thread = None
        
        logger.info(f"✅ Blockchain-style network initialized")
        logger.info(f"   Copilot ID: {copilot_id}")
        logger.info(f"   Network ID: {self.current_network.network_id}")
    
    def _create_network(self) -> NetworkChainState:
        """Create a new network (genesis)"""
        network_id = hashlib.sha256(
            f"{self.copilot_id}{time.time()}".encode()
        ).hexdigest()[:16]
        
        return NetworkChainState(
            network_id=network_id,
            genesis_timestamp=time.time(),
            peer_count=1,
            block_height=0,
            latest_hash="",
            peers={self.copilot_id}
        )
    
    def start(self):
        """Start the P2P network"""
        try:
            # Create UDP socket
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            
            # On macOS/BSD, also set SO_REUSEPORT
            try:
                self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEPORT, 1)
            except AttributeError:
                pass  # Not available on all platforms
            
            # Bind to port with fallback
            try:
                self.sock.bind(('', self.port))
                logger.info(f"✅ Bound to port {self.port}")
            except OSError as e:
                if e.errno == 48:  # Address already in use
                    # Try alternative ports
                    for alt_port in range(self.port + 1, self.port + 10):
                        try:
                            self.sock.bind(('', alt_port))
                            self.port = alt_port
                            logger.info(f"⚠️  Port conflict - using alternative port {alt_port}")
                            break
                        except OSError:
                            continue
                    else:
                        raise Exception("Could not find available port")
                else:
                    raise
            
            # Join multicast group
            mreq = struct.pack('4sl', socket.inet_aton(self.multicast_group), 
                             socket.INADDR_ANY)
            self.sock.setsockopt(socket.IPPROTO_IP, socket.IP_ADD_MEMBERSHIP, mreq)
            
            self.running = True
            
            # Start listening thread
            self.listen_thread = threading.Thread(target=self._listen_loop, daemon=True)
            self.listen_thread.start()
            
            # Start consensus thread (handles network merges)
            self.consensus_thread = threading.Thread(target=self._consensus_loop, daemon=True)
            self.consensus_thread.start()
            
            logger.info("🌐 Blockchain-style network started")
            logger.info(f"   Network: {self.current_network.network_id}")
            
            # Announce presence
            self._broadcast_network_state()
            
        except Exception as e:
            logger.error(f"Failed to start network: {e}")
            raise
    
    def stop(self):
        """Stop the network"""
        self.running = False
        if self.sock:
            self.sock.close()
        logger.info("Network stopped")
    
    def broadcast_alert(self, alert_type: str, lat: float, lon: float, 
                       data: Dict, ttl: int = 5):
        """Broadcast an alert as a new block in the chain"""
        # Get previous hash (blockchain style)
        previous_hash = ""
        if self.message_chain:
            previous_hash = self.message_chain[-1].calculate_hash()
        
        message = GossipMessage(
            id=self._generate_message_id(),
            type=alert_type,
            sender_id=self.copilot_id,
            timestamp=time.time(),
            lat=lat,
            lon=lon,
            data=data,
            ttl=ttl,
            network_id=self.current_network.network_id,
            block_height=self.current_network.block_height + 1,
            previous_hash=previous_hash
        )
        
        # Add to our chain
        self._add_message_to_chain(message)
        
        # Broadcast to network
        self._broadcast_message(message)
        logger.info(f"📡 Broadcast {alert_type}: {data.get('description', '')}")
    
    def broadcast_location(self, lat: float, lon: float, speed: float, heading: float):
        """Broadcast location update"""
        previous_hash = ""
        if self.message_chain:
            previous_hash = self.message_chain[-1].calculate_hash()
        
        message = GossipMessage(
            id=self._generate_message_id(),
            type='location',
            sender_id=self.copilot_id,
            timestamp=time.time(),
            lat=lat,
            lon=lon,
            data={'speed': speed, 'heading': heading},
            ttl=2,
            network_id=self.current_network.network_id,
            block_height=self.current_network.block_height + 1,
            previous_hash=previous_hash
        )
        
        self._add_message_to_chain(message)
        self._broadcast_message(message)
    
    def get_nearby_alerts(self, lat: float, lon: float, 
                         radius_km: float = 5.0) -> List[GossipMessage]:
        """Get alerts near a location from current chain"""
        nearby = []
        current_time = time.time()
        
        # Check main chain
        for message in self.message_chain:
            if current_time - message.timestamp > 1800:  # 30 min
                continue
            
            if message.type == 'location':
                continue
            
            distance = geodesic((lat, lon), (message.lat, message.lon)).kilometers
            if distance <= radius_km:
                nearby.append(message)
        
        # Check orphaned messages (might have unique data)
        for message in self.orphaned_messages:
            if current_time - message.timestamp > 1800:
                continue
            
            if message.type == 'location':
                continue
            
            distance = geodesic((lat, lon), (message.lat, message.lon)).kilometers
            if distance <= radius_km:
                # Check if this is unique data not in main chain
                if not any(m.id == message.id for m in self.message_chain):
                    nearby.append(message)
        
        nearby.sort(key=lambda m: geodesic((lat, lon), (m.lat, m.lon)).kilometers)
        return nearby
    
    def _consensus_loop(self):
        """
        Consensus loop - handles network merges (like blockchain reorg)
        Runs periodically to check for larger networks
        """
        while self.running:
            try:
                time.sleep(5)  # Check every 5 seconds
                
                # Broadcast our network state
                if time.time() - self.last_network_broadcast > self.network_broadcast_interval:
                    self._broadcast_network_state()
                    self.last_network_broadcast = time.time()
                
                # Check if we should merge with a larger network
                self._check_for_network_merge()
                
            except Exception as e:
                if self.running:
                    logger.error(f"Consensus loop error: {e}")
    
    def _check_for_network_merge(self):
        """
        Check if we should merge with a larger network (longest chain rule)
        Similar to blockchain reorganization
        """
        # Find largest network
        largest_network = None
        largest_peer_count = self.current_network.peer_count
        
        for network_id, network_state in self.known_networks.items():
            if network_id == self.current_network.network_id:
                continue
            
            # Larger network found (longest chain rule)
            if network_state.peer_count > largest_peer_count:
                largest_network = network_state
                largest_peer_count = network_state.peer_count
        
        if largest_network:
            logger.info("")
            logger.info("🔄 NETWORK MERGE DETECTED")
            logger.info(f"   Current network: {self.current_network.peer_count} peers")
            logger.info(f"   Larger network: {largest_network.peer_count} peers")
            logger.info("   Initiating chain reorganization...")
            
            # Perform chain reorganization
            self._reorganize_chain(largest_network)
    
    def _reorganize_chain(self, new_network: NetworkChainState):
        """
        Reorganize chain to join larger network
        Preserve unique data from old chain (orphaned blocks)
        """
        old_network = self.current_network
        old_chain = self.message_chain.copy()
        
        logger.info(f"📊 Analyzing chains for unique data...")
        
        # Step 1: Identify unique messages in our old chain
        unique_messages = []
        
        for old_msg in old_chain:
            # Skip location updates (too volatile)
            if old_msg.type == 'location':
                continue
            
            # Check if message is unique to our chain
            is_unique = True
            
            # Compare by content, not just ID (same incident might have different IDs)
            for msg in self.message_chain:
                if (msg.type == old_msg.type and
                    msg.sender_id == old_msg.sender_id and
                    abs(msg.timestamp - old_msg.timestamp) < 60 and  # Within 1 min
                    geodesic((msg.lat, msg.lon), (old_msg.lat, old_msg.lon)).kilometers < 0.1):  # Same location
                    is_unique = False
                    break
            
            if is_unique:
                unique_messages.append(old_msg)
        
        logger.info(f"   Found {len(unique_messages)} unique messages to preserve")
        
        # Step 2: Check if unique messages have newer/valuable data in geolocation
        preserved_messages = []
        
        for unique_msg in unique_messages:
            # Check if this data is valuable (within geolocation)
            is_valuable = self._is_message_valuable(unique_msg, new_network)
            
            if is_valuable:
                preserved_messages.append(unique_msg)
                logger.info(f"   ✅ Preserving: {unique_msg.type} - {unique_msg.data.get('description', '')}")
        
        logger.info(f"   Preserving {len(preserved_messages)} valuable messages")
        
        # Step 3: Move old chain to orphaned (backup)
        self.orphaned_messages.extend(old_chain)
        
        # Step 4: Switch to new network
        self.current_network = new_network
        self.current_network.peers.add(self.copilot_id)
        
        # Step 5: Re-broadcast preserved messages to new network
        for msg in preserved_messages:
            # Update message with new network ID and block height
            msg.network_id = self.current_network.network_id
            msg.block_height = self.current_network.block_height + 1
            msg.ttl = 5  # Reset TTL
            
            # Add to new chain
            self._add_message_to_chain(msg)
            
            # Broadcast to new network
            self._broadcast_message(msg)
            
            logger.info(f"   📡 Re-broadcast preserved: {msg.type}")
        
        logger.info("")
        logger.info("✅ CHAIN REORGANIZATION COMPLETE")
        logger.info(f"   Joined network: {self.current_network.network_id}")
        logger.info(f"   New peer count: {self.current_network.peer_count}")
        logger.info(f"   Preserved: {len(preserved_messages)} unique messages")
        logger.info("")
        
        # Trigger callback if registered
        if self.network_merge_callback:
            self.network_merge_callback(old_network, new_network, preserved_messages)
    
    def _is_message_valuable(self, message: GossipMessage, 
                            new_network: NetworkChainState) -> bool:
        """
        Determine if a message contains valuable data worth preserving
        
        Criteria:
        - Is it recent? (< 30 minutes old)
        - Is it in our geolocation? (within reasonable distance)
        - Is it important data? (accident, hazard, traffic vs location)
        - Does new network lack this data?
        """
        current_time = time.time()
        
        # Must be recent
        if current_time - message.timestamp > 1800:  # 30 minutes
            return False
        
        # Location updates are not valuable (too volatile)
        if message.type == 'location':
            return False
        
        # Important message types are valuable
        valuable_types = ['traffic', 'hazard', 'accident', 'police', 'fuel_station', 'alert']
        if message.type not in valuable_types:
            return False
        
        # Check if new network already has similar data
        for chain_msg in self.message_chain:
            if (chain_msg.type == message.type and
                abs(chain_msg.timestamp - message.timestamp) < 300 and  # Within 5 min
                geodesic((chain_msg.lat, chain_msg.lon), 
                        (message.lat, message.lon)).kilometers < 0.5):  # Same location
                # New network already has this data
                return False
        
        # This is valuable, unique data!
        return True
    
    def _listen_loop(self):
        """Main listening loop"""
        while self.running:
            try:
                self.sock.settimeout(1.0)
                data, addr = self.sock.recvfrom(8192)  # Larger buffer for network state
                
                message_dict = json.loads(data.decode('utf-8'))
                
                # Check if it's a network state announcement
                if message_dict.get('_type') == 'network_state':
                    self._handle_network_state(message_dict)
                else:
                    # Regular message
                    message = GossipMessage.from_dict(message_dict)
                    self._handle_message(message, addr)
                
            except socket.timeout:
                continue
            except json.JSONDecodeError:
                continue
            except Exception as e:
                if self.running:
                    logger.error(f"Listen loop error: {e}")
    
    def _handle_network_state(self, state_dict: Dict):
        """Handle network state announcement from peer"""
        try:
            network_state = NetworkChainState.from_dict(state_dict['network_state'])
            peer_id = state_dict.get('peer_id')
            
            # Update known networks
            self.known_networks[network_state.network_id] = network_state
            
            # Update our network if it's the same
            if network_state.network_id == self.current_network.network_id:
                if peer_id and peer_id != self.copilot_id:
                    self.current_network.peers.add(peer_id)
                    self.current_network.peer_count = len(self.current_network.peers)
            
            logger.debug(f"📊 Network discovered: {network_state.peer_count} peers")
            
        except Exception as e:
            logger.debug(f"Error handling network state: {e}")
    
    def _handle_message(self, message: GossipMessage, addr: tuple):
        """Handle received message"""
        # Ignore our own messages
        if message.sender_id == self.copilot_id:
            return
        
        # Check if seen
        if message.id in self.messages_seen:
            return
        
        # Mark as seen
        self.messages_seen.add(message.id)
        
        # Update peer info
        self.peers[message.sender_id] = time.time()
        
        # Add to appropriate chain
        if message.network_id == self.current_network.network_id:
            # Same network - add to main chain
            self._add_message_to_chain(message)
        else:
            # Different network - store for potential merge
            self.orphaned_messages.append(message)
        
        logger.debug(f"📨 Received {message.type} from {message.sender_id[:8]}")
        
        # Call handler
        if message.type in self.message_handlers:
            try:
                self.message_handlers[message.type](message)
            except Exception as e:
                logger.error(f"Handler error: {e}")
        
        # Propagate (gossip)
        if message.ttl > 1:
            message.ttl -= 1
            self._broadcast_message(message)
    
    def _add_message_to_chain(self, message: GossipMessage):
        """Add message to chain (like adding block to blockchain)"""
        self.message_chain.append(message)
        self.messages_by_id[message.id] = message
        self.current_network.block_height += 1
        self.current_network.latest_hash = message.calculate_hash()
    
    def _broadcast_message(self, message: GossipMessage):
        """Broadcast message to network"""
        try:
            data = json.dumps(message.to_dict()).encode('utf-8')
            self.sock.sendto(data, (self.multicast_group, self.port))
        except Exception as e:
            logger.error(f"Broadcast error: {e}")
    
    def _broadcast_network_state(self):
        """Broadcast our network state (like blockchain nodes announcing their chain)"""
        try:
            # Update peer count
            self.current_network.peer_count = len(self.current_network.peers)
            
            state_announcement = {
                '_type': 'network_state',
                'peer_id': self.copilot_id,
                'network_state': self.current_network.to_dict()
            }
            
            data = json.dumps(state_announcement).encode('utf-8')
            self.sock.sendto(data, (self.multicast_group, self.port))
            
            logger.debug(f"📡 Broadcast network state: {self.current_network.peer_count} peers")
            
        except Exception as e:
            logger.error(f"Network state broadcast error: {e}")
    
    def _generate_message_id(self) -> str:
        """Generate unique message ID"""
        data = f"{self.copilot_id}_{time.time()}_{id(self)}"
        return hashlib.sha256(data.encode()).hexdigest()[:16]
    
    def register_handler(self, message_type: str, handler):
        """Register message handler"""
        self.message_handlers[message_type] = handler
    
    def register_merge_callback(self, callback):
        """Register callback for network merges"""
        self.network_merge_callback = callback
    
    def get_active_peers(self) -> List[str]:
        """Get active peers"""
        return list(self.current_network.peers)
    
    def get_network_stats(self) -> Dict:
        """Get network statistics"""
        return {
            'network_id': self.current_network.network_id,
            'peer_count': self.current_network.peer_count,
            'block_height': self.current_network.block_height,
            'chain_length': len(self.message_chain),
            'orphaned_messages': len(self.orphaned_messages),
            'known_networks': len(self.known_networks)
        }
    
    def cleanup(self):
        """Clean up resources"""
        self.stop()
        logger.info("Network cleaned up")