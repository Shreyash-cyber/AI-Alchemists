from typing import List, Dict, Any, Optional
from sentence_transformers import SentenceTransformer
from core.config import settings
import logging
import numpy as np

logger = logging.getLogger(__name__)

class VectorDB:
    """Vector database for AI embeddings and semantic search"""
    
    def __init__(self):
        self.model = SentenceTransformer('all-MiniLM-L6-v2')  # Fast, efficient model
        self.client = None
        self.dimension = 384  # Model output dimension
        
    async def connect(self):
        """Connect to vector database"""
        try:
            if settings.use_pinecone and settings.pinecone_api_key:
                await self._connect_pinecone()
            else:
                await self._connect_qdrant()
        except Exception as e:
            logger.warning(f"Vector DB connection failed: {e}. Running without vector DB.")
    
    async def _connect_pinecone(self):
        """Connect to Pinecone"""
        import pinecone
        pinecone.init(api_key=settings.pinecone_api_key, environment=settings.pinecone_environment)
        
        # Create index if not exists
        if 'ai-alchemist' not in pinecone.list_indexes():
            pinecone.create_index('ai-alchemist', dimension=self.dimension, metric='cosine')
        
        self.client = pinecone.Index('ai-alchemist')
        logger.info("✅ Connected to Pinecone")
    
    async def _connect_qdrant(self):
        """Connect to Qdrant (local)"""
        from qdrant_client import QdrantClient
        from qdrant_client.models import Distance, VectorParams
        
        self.client = QdrantClient(url=settings.qdrant_url)
        
        # Create collection if not exists
        try:
            self.client.get_collection('ai_alchemist')
        except:
            self.client.create_collection(
                collection_name='ai_alchemist',
                vectors_config=VectorParams(size=self.dimension, distance=Distance.COSINE)
            )
        
        logger.info("✅ Connected to Qdrant")
    
    def create_embedding(self, text: str) -> List[float]:
        """Create embedding from text"""
        return self.model.encode(text).tolist()
    
    async def store_event(self, client_id: int, event_id: int, event_data: Dict[str, Any]):
        """Store security event embedding"""
        if not self.client:
            return
        
        # Create text representation
        text = f"{event_data.get('event_type', '')} {event_data.get('severity', '')} {event_data.get('message', '')} user:{event_data.get('user', '')} ip:{event_data.get('source_ip', '')}"
        
        # Generate embedding
        embedding = self.create_embedding(text)
        
        # Store in vector DB
        if settings.use_pinecone:
            self.client.upsert(vectors=[(
                f"client_{client_id}_event_{event_id}",
                embedding,
                {"client_id": client_id, "event_id": event_id, **event_data}
            )])
        else:
            from qdrant_client.models import PointStruct
            self.client.upsert(
                collection_name='ai_alchemist',
                points=[PointStruct(
                    id=event_id,
                    vector=embedding,
                    payload={"client_id": client_id, "event_id": event_id, **event_data}
                )]
            )
    
    async def find_similar_events(self, client_id: int, event_text: str, limit: int = 10) -> List[Dict]:
        """Find similar security events for a client"""
        if not self.client:
            return []
        
        # Generate query embedding
        query_embedding = self.create_embedding(event_text)
        
        # Search
        if settings.use_pinecone:
            results = self.client.query(
                vector=query_embedding,
                filter={"client_id": client_id},
                top_k=limit,
                include_metadata=True
            )
            return [{"score": r.score, "metadata": r.metadata} for r in results.matches]
        else:
            results = self.client.search(
                collection_name='ai_alchemist',
                query_vector=query_embedding,
                query_filter={"must": [{"key": "client_id", "match": {"value": client_id}}]},
                limit=limit
            )
            return [{"score": r.score, "metadata": r.payload} for r in results]
    
    async def get_client_patterns(self, client_id: int) -> Dict[str, Any]:
        """Analyze patterns for a specific client"""
        if not self.client:
            return {"patterns": [], "insights": "Vector DB not available"}
        
        # Get all client events
        if settings.use_pinecone:
            results = self.client.query(
                vector=[0] * self.dimension,
                filter={"client_id": client_id},
                top_k=1000,
                include_metadata=True
            )
            events = [r.metadata for r in results.matches]
        else:
            results = self.client.scroll(
                collection_name='ai_alchemist',
                scroll_filter={"must": [{"key": "client_id", "match": {"value": client_id}}]},
                limit=1000
            )
            events = [r.payload for r in results[0]]
        
        # Analyze patterns
        patterns = self._analyze_patterns(events)
        return patterns
    
    def _analyze_patterns(self, events: List[Dict]) -> Dict[str, Any]:
        """Analyze event patterns"""
        if not events:
            return {"patterns": [], "insights": "No events to analyze"}
        
        # Count by type
        type_counts = {}
        severity_counts = {}
        user_counts = {}
        ip_counts = {}
        
        for event in events:
            event_type = event.get('event_type', 'unknown')
            severity = event.get('severity', 'unknown')
            user = event.get('user', 'unknown')
            ip = event.get('source_ip', 'unknown')
            
            type_counts[event_type] = type_counts.get(event_type, 0) + 1
            severity_counts[severity] = severity_counts.get(severity, 0) + 1
            user_counts[user] = user_counts.get(user, 0) + 1
            ip_counts[ip] = ip_counts.get(ip, 0) + 1
        
        # Find top patterns
        top_types = sorted(type_counts.items(), key=lambda x: x[1], reverse=True)[:5]
        top_users = sorted(user_counts.items(), key=lambda x: x[1], reverse=True)[:5]
        top_ips = sorted(ip_counts.items(), key=lambda x: x[1], reverse=True)[:5]
        
        return {
            "total_events": len(events),
            "top_event_types": [{"type": t, "count": c} for t, c in top_types],
            "severity_distribution": severity_counts,
            "top_users": [{"user": u, "count": c} for u, c in top_users],
            "top_ips": [{"ip": i, "count": c} for i, c in top_ips],
            "insights": self._generate_insights(type_counts, severity_counts, user_counts)
        }
    
    def _generate_insights(self, types, severities, users) -> str:
        """Generate AI insights"""
        insights = []
        
        # Check for high-risk patterns
        if severities.get('critical', 0) > 10:
            insights.append(f"⚠️ High number of critical events ({severities['critical']})")
        
        # Check for suspicious users
        if users:
            max_user, max_count = max(users.items(), key=lambda x: x[1])
            if max_count > 50:
                insights.append(f"👤 User '{max_user}' has unusually high activity ({max_count} events)")
        
        # Check for attack patterns
        if types.get('security_threat', 0) > 5:
            insights.append(f"🚨 Multiple security threats detected ({types['security_threat']})")
        
        return " | ".join(insights) if insights else "✅ Normal activity patterns"

vector_db = VectorDB()
