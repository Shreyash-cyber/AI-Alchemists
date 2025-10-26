from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import json
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
import joblib
import os
from core.config import settings
import logging

logger = logging.getLogger(__name__)

# Import vector DB for enhanced learning
try:
    from services.vector_db import vector_db
    VECTOR_DB_AVAILABLE = True
except:
    VECTOR_DB_AVAILABLE = False
    logger.warning("Vector DB not available, using basic ML only")

class AdaptiveAIEngine:
    def __init__(self):
        self.models_dir = "models/client_models"
        self.ensure_models_directory()
        self.client_models = {}
        self.client_scalers = {}
        
    def ensure_models_directory(self):
        """Create models directory if it doesn't exist"""
        os.makedirs(self.models_dir, exist_ok=True)
    
    async def learn_from_client_data(self, client_id: int, security_events: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Learn client-specific patterns and update baseline"""
        try:
            # Extract features from security events
            features = self._extract_features(security_events)
            
            if len(features) < 10:  # Need minimum data for training
                return {"status": "insufficient_data", "events_needed": 10 - len(features)}
            
            # Train or update client-specific model
            model_path = f"{self.models_dir}/client_{client_id}_model.pkl"
            scaler_path = f"{self.models_dir}/client_{client_id}_scaler.pkl"
            
            # Initialize or load existing model
            if os.path.exists(model_path):
                model = joblib.load(model_path)
                scaler = joblib.load(scaler_path)
                logger.info(f"Loaded existing model for client {client_id}")
            else:
                model = IsolationForest(contamination=0.1, random_state=42)
                scaler = StandardScaler()
                logger.info(f"Created new model for client {client_id}")
            
            # Prepare and scale features
            X = np.array(features)
            X_scaled = scaler.fit_transform(X)
            
            # Train the model
            model.fit(X_scaled)
            
            # Save updated model and scaler
            joblib.dump(model, model_path)
            joblib.dump(scaler, scaler_path)
            
            # Store in memory for quick access
            self.client_models[client_id] = model
            self.client_scalers[client_id] = scaler
            
            # Store embeddings in vector DB for semantic search
            if VECTOR_DB_AVAILABLE:
                try:
                    for event in security_events[:100]:  # Store top 100
                        await vector_db.store_event(client_id, event.get('id', 0), event)
                    logger.info(f"Stored {min(100, len(security_events))} embeddings in vector DB")
                except Exception as e:
                    logger.warning(f"Vector DB storage failed: {e}")
            
            # Calculate baseline metrics
            anomaly_scores = model.decision_function(X_scaled)
            baseline_score = np.mean(anomaly_scores)
            
            learning_result = {
                "status": "success",
                "client_id": client_id,
                "events_processed": len(features),
                "baseline_score": float(baseline_score),
                "model_updated": datetime.utcnow().isoformat(),
                "anomaly_threshold": float(np.percentile(anomaly_scores, 10)),
                "patterns_learned": self._identify_patterns(security_events),
                "risk_profile": self._calculate_risk_profile(security_events)
            }
            
            logger.info(f"Successfully updated AI model for client {client_id}")
            return learning_result
            
        except Exception as e:
            logger.error(f"Failed to learn from client data: {e}")
            return {"status": "error", "message": str(e)}
    
    async def detect_anomalies(self, client_id: int, new_events: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Detect anomalies using client-specific model OR default rules"""
        try:
            # Load client model
            model_path = f"{self.models_dir}/client_{client_id}_model.pkl"
            scaler_path = f"{self.models_dir}/client_{client_id}_scaler.pkl"
            
            # If no trained model, use default rules
            if not os.path.exists(model_path):
                return await self._detect_with_default_rules(client_id, new_events)
            
            model = self.client_models.get(client_id) or joblib.load(model_path)
            scaler = self.client_scalers.get(client_id) or joblib.load(scaler_path)
            
            # Extract and scale features
            features = self._extract_features(new_events)
            if not features:
                return {"status": "no_features", "message": "No features extracted"}
            
            X = np.array(features)
            X_scaled = scaler.transform(X)
            
            # Detect anomalies
            anomaly_scores = model.decision_function(X_scaled)
            predictions = model.predict(X_scaled)
            
            # Identify anomalous events
            anomalies = []
            for i, (event, score, prediction) in enumerate(zip(new_events, anomaly_scores, predictions)):
                if prediction == -1:  # Anomaly detected
                    anomaly_data = {
                        "event_id": event.get("id", f"event_{i}"),
                        "anomaly_score": float(score),
                        "confidence": float(abs(score) * 100),
                        "event_type": event.get("type", "unknown"),
                        "user": event.get("user", "unknown"),
                        "timestamp": event.get("timestamp", datetime.utcnow().isoformat()),
                        "risk_level": self._calculate_risk_level(score)
                    }
                    
                    # Find similar events using vector DB
                    if VECTOR_DB_AVAILABLE:
                        try:
                            event_text = f"{event.get('type', '')} {event.get('user', '')} {event.get('message', '')}"
                            similar = await vector_db.find_similar_events(client_id, event_text, limit=5)
                            anomaly_data['similar_events'] = similar
                            anomaly_data['explanation'] = self._explain_anomaly(event, similar)
                        except Exception as e:
                            logger.warning(f"Similar event search failed: {e}")
                    
                    anomalies.append(anomaly_data)
            
            return {
                "status": "success",
                "client_id": client_id,
                "events_analyzed": len(new_events),
                "anomalies_detected": len(anomalies),
                "anomalies": anomalies,
                "overall_risk_score": float(np.mean(np.abs(anomaly_scores))),
                "analysis_timestamp": datetime.utcnow().isoformat(),
                "detection_method": "ml_model",
                "model_trained": True
            }
            
        except Exception as e:
            logger.error(f"Anomaly detection failed: {e}")
            return {"status": "error", "message": str(e)}
    
    def _extract_features(self, events: List[Dict[str, Any]]) -> List[List[float]]:
        """Extract numerical features from security events"""
        features = []
        
        for event in events:
            try:
                # Time-based features
                timestamp = datetime.fromisoformat(event.get("timestamp", datetime.utcnow().isoformat()).replace("Z", "+00:00"))
                hour_of_day = timestamp.hour
                day_of_week = timestamp.weekday()
                
                # Event type encoding
                event_type_map = {
                    "login_attempt": 1, "data_access": 2, "file_download": 3,
                    "network_scan": 4, "privilege_escalation": 5, "data_exfiltration": 6
                }
                event_type_encoded = event_type_map.get(event.get("type", ""), 0)
                
                # Severity encoding
                severity_map = {"Low": 1, "Medium": 2, "High": 3, "Critical": 4}
                severity_encoded = severity_map.get(event.get("severity", "Medium"), 2)
                
                # User behavior features
                user_hash = hash(event.get("user", "")) % 1000  # Simple user encoding
                
                # IP-based features (if available)
                ip_parts = event.get("ip", "192.168.1.1").split(".")
                ip_encoded = sum(int(part) for part in ip_parts if part.isdigit())
                
                feature_vector = [
                    hour_of_day, day_of_week, event_type_encoded,
                    severity_encoded, user_hash, ip_encoded,
                    event.get("confidence", 0.5)
                ]
                
                features.append(feature_vector)
                
            except Exception as e:
                logger.warning(f"Failed to extract features from event: {e}")
                continue
        
        return features
    
    def _identify_patterns(self, events: List[Dict[str, Any]]) -> List[str]:
        """Identify common patterns in security events"""
        patterns = []
        
        # Time-based patterns
        hours = [datetime.fromisoformat(e.get("timestamp", datetime.utcnow().isoformat()).replace("Z", "+00:00")).hour for e in events]
        if len(set(hours)) < 6:
            patterns.append("Activity concentrated in specific time windows")
        
        # User patterns
        users = [e.get("user", "") for e in events]
        unique_users = len(set(users))
        if unique_users < len(users) * 0.3:
            patterns.append("Repeated activity from same users")
        
        # Event type patterns
        event_types = [e.get("type", "") for e in events]
        most_common_type = max(set(event_types), key=event_types.count)
        if event_types.count(most_common_type) > len(events) * 0.5:
            patterns.append(f"High frequency of {most_common_type} events")
        
        return patterns or ["Normal distributed activity patterns"]
    
    def _calculate_risk_profile(self, events: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calculate client risk profile"""
        severities = [e.get("severity", "Medium") for e in events]
        severity_counts = {s: severities.count(s) for s in ["Critical", "High", "Medium", "Low"]}
        
        # Calculate risk score
        risk_score = (
            severity_counts.get("Critical", 0) * 4 +
            severity_counts.get("High", 0) * 3 +
            severity_counts.get("Medium", 0) * 2 +
            severity_counts.get("Low", 0) * 1
        ) / len(events) if events else 0
        
        return {
            "overall_risk": "High" if risk_score > 2.5 else "Medium" if risk_score > 1.5 else "Low",
            "risk_score": round(risk_score, 2),
            "severity_distribution": severity_counts,
            "total_events": len(events)
        }
    
    def _calculate_risk_level(self, anomaly_score: float) -> str:
        """Calculate risk level based on anomaly score"""
        abs_score = abs(anomaly_score)
        if abs_score > 0.5:
            return "Critical"
        elif abs_score > 0.3:
            return "High"
        elif abs_score > 0.1:
            return "Medium"
        else:
            return "Low"
    
    async def _detect_with_default_rules(self, client_id: int, new_events: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Use default rules when ML model not trained yet"""
        from services.default_rules import default_rules
        
        anomalies = []
        for i, event in enumerate(new_events):
            result = default_rules.check_event(event)
            
            if result['is_anomaly']:
                anomalies.append({
                    "event_id": event.get("id", f"event_{i}"),
                    "anomaly_score": result['risk_score'] / 100,
                    "confidence": result['confidence'] * 100,
                    "event_type": event.get("type", "unknown"),
                    "user": event.get("user", "unknown"),
                    "timestamp": event.get("timestamp", datetime.utcnow().isoformat()),
                    "risk_level": "Critical" if result['risk_score'] > 70 else "High" if result['risk_score'] > 50 else "Medium",
                    "rules_triggered": result['rules_triggered'],
                    "explanation": " | ".join(result['rules_triggered'])
                })
        
        return {
            "status": "success",
            "client_id": client_id,
            "events_analyzed": len(new_events),
            "anomalies_detected": len(anomalies),
            "anomalies": anomalies,
            "overall_risk_score": sum(a['anomaly_score'] for a in anomalies) / len(new_events) if new_events else 0,
            "analysis_timestamp": datetime.utcnow().isoformat(),
            "detection_method": "default_rules",
            "model_trained": False,
            "note": "Using default rules. Train model with /api/v1/ai/train/{client_id} for better accuracy"
        }
    
    def _explain_anomaly(self, event: Dict, similar_events: List) -> str:
        """Generate explanation for why event is anomalous"""
        reasons = []
        
        if event.get('severity') in ['Critical', 'High']:
            reasons.append(f"High severity: {event.get('severity')}")
        
        if not similar_events:
            reasons.append("No similar historical events found")
        elif len(similar_events) < 2:
            reasons.append("Very rare event pattern")
        
        if event.get('type') in ['privilege_escalation', 'data_exfiltration']:
            reasons.append("High-risk event type")
        
        return " | ".join(reasons) if reasons else "Unusual pattern detected by ML model"

# Global adaptive AI engine
adaptive_ai = AdaptiveAIEngine()

# Alias for backward compatibility
ai_learning = adaptive_ai

# Export for easy access
__all__ = ['adaptive_ai', 'ai_learning', 'AdaptiveAIEngine']