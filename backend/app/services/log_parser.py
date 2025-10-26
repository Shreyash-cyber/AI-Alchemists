import re
import json
from datetime import datetime
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)

class LogParser:
    """Parse various log formats into normalized structure"""
    
    PATTERNS = {
        'apache': r'(?P<ip>\S+) \S+ \S+ \[(?P<timestamp>[^\]]+)\] "(?P<method>\S+) (?P<path>\S+) (?P<protocol>\S+)" (?P<status>\d+) (?P<bytes>\d+)',
        'nginx': r'(?P<ip>\S+) - \S+ \[(?P<timestamp>[^\]]+)\] "(?P<method>\S+) (?P<path>\S+) (?P<protocol>\S+)" (?P<status>\d+) (?P<bytes>\d+)',
        'syslog': r'(?P<timestamp>\w+\s+\d+\s+\d+:\d+:\d+) (?P<host>\S+) (?P<process>\S+): (?P<message>.*)',
        'windows': r'Event ID: (?P<event_id>\d+).*User: (?P<user>\S+)',
        'custom': r'(?P<timestamp>\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}) \| (?P<level>\w+) \| (?P<message>.*)'
    }
    
    async def parse(self, raw_log: str, source: Optional[str] = None) -> Dict[str, Any]:
        """Parse log into normalized format"""
        try:
            if self._is_json(raw_log):
                return await self._parse_json(raw_log)
            
            for pattern_name, pattern in self.PATTERNS.items():
                match = re.match(pattern, raw_log)
                if match:
                    return await self._normalize(match.groupdict(), pattern_name)
            
            return await self._parse_generic(raw_log)
        except Exception as e:
            logger.error(f"Parse error: {e}")
            return await self._parse_generic(raw_log)
    
    def _is_json(self, log: str) -> bool:
        try:
            json.loads(log)
            return True
        except:
            return False
    
    async def _parse_json(self, log: str) -> Dict[str, Any]:
        data = json.loads(log)
        return {
            'event_type': data.get('event_type', self._classify_event(str(data))),
            'severity': self._map_severity(data.get('level', 'info')),
            'user': data.get('user') or data.get('username'),
            'source_ip': data.get('ip') or data.get('source_ip'),
            'timestamp': data.get('timestamp', datetime.utcnow().isoformat()),
            'message': data.get('message', str(data)),
            'parsed_data': data
        }
    
    async def _normalize(self, data: Dict, pattern_type: str) -> Dict[str, Any]:
        return {
            'event_type': self._classify_event(str(data)),
            'severity': self._determine_severity(data),
            'user': data.get('user'),
            'source_ip': data.get('ip'),
            'timestamp': data.get('timestamp', datetime.utcnow().isoformat()),
            'message': data.get('message', str(data)),
            'parsed_data': data
        }
    
    def _classify_event(self, text: str) -> str:
        text = text.lower()
        if any(k in text for k in ['login', 'auth', 'signin']):
            return 'authentication'
        elif any(k in text for k in ['access', 'permission', 'denied']):
            return 'access_control'
        elif any(k in text for k in ['error', 'exception', 'fail']):
            return 'error'
        elif any(k in text for k in ['attack', 'threat', 'malicious']):
            return 'security_threat'
        return 'general'
    
    def _determine_severity(self, data: Dict) -> str:
        level = str(data.get('level', '')).lower()
        status = int(data.get('status', 0))
        
        if level in ['critical', 'fatal'] or status >= 500:
            return 'critical'
        elif level in ['error', 'err'] or status >= 400:
            return 'high'
        elif level in ['warning', 'warn']:
            return 'medium'
        return 'low'
    
    def _map_severity(self, level: str) -> str:
        level = level.lower()
        mapping = {
            'critical': 'critical', 'fatal': 'critical',
            'error': 'high', 'err': 'high',
            'warning': 'medium', 'warn': 'medium',
            'info': 'low', 'debug': 'low'
        }
        return mapping.get(level, 'low')
    
    async def _parse_generic(self, log: str) -> Dict[str, Any]:
        return {
            'event_type': self._classify_event(log),
            'severity': 'low',
            'message': log,
            'timestamp': datetime.utcnow().isoformat(),
            'parsed_data': {'raw': log}
        }

log_parser = LogParser()
