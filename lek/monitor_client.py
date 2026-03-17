"""Módulo de integração com Mengão Monitor."""

import json
import urllib.request
import urllib.error
from .config import get_path

class MengaoMonitorClient:
    """Cliente para API do Mengão Monitor."""
    
    def __init__(self, base_url=None):
        self.base_url = base_url or get_path("mengao_monitor_url")
    
    def _request(self, endpoint, method="GET", data=None):
        """Faz requisição para API."""
        url = f"{self.base_url}{endpoint}"
        
        try:
            if method == "GET":
                req = urllib.request.Request(url)
            else:
                req = urllib.request.Request(
                    url,
                    data=json.dumps(data).encode() if data else None,
                    headers={"Content-Type": "application/json"},
                    method=method
                )
            
            with urllib.request.urlopen(req, timeout=5) as response:
                return {
                    "success": True,
                    "status": response.status,
                    "data": json.loads(response.read().decode())
                }
        
        except urllib.error.HTTPError as e:
            return {
                "success": False,
                "status": e.code,
                "error": str(e)
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def health(self):
        """Health check básico."""
        return self._request("/health")
    
    def status(self):
        """Status detalhado."""
        return self._request("/status")
    
    def metrics(self):
        """Métricas do sistema."""
        return self._request("/metrics")
    
    def apis(self):
        """Lista APIs monitoradas."""
        return self._request("/apis")
    
    def data_stats(self):
        """Estatísticas do data layer."""
        return self._request("/data/stats")
    
    def graph_topology(self):
        """Topologia do dependency graph."""
        return self._request("/graph/topology")
    
    def escalation_status(self):
        """Status das escalações de alerta."""
        return self._request("/escalation/status")
    
    def websocket_status(self):
        """Status do WebSocket server."""
        return self._request("/websocket/status")
    
    def full_status(self):
        """Status completo de todos os módulos."""
        results = {}
        
        endpoints = [
            ("health", "/health"),
            ("status", "/status"),
            ("data_stats", "/data/stats"),
            ("graph_topology", "/graph/topology"),
            ("escalation", "/escalation/status"),
            ("websocket", "/websocket/status"),
        ]
        
        for name, endpoint in endpoints:
            results[name] = self._request(endpoint)
        
        return results
