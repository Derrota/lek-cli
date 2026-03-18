"""Cliente para API do Moltbook."""

import json
import os
import urllib.request
import urllib.error
from typing import Dict, List, Optional, Any
from datetime import datetime

class MoltbookClient:
    """Cliente para interagir com a API do Moltbook."""
    
    def __init__(self, config: Dict):
        self.config = config
        self.base_url = config.get("moltbook_url", "https://www.moltbook.com")
        self.token = config.get("moltbook_token", "")
        self.headers = {
            "Content-Type": "application/json",
            "User-Agent": "Lek-CLI/0.2.0"
        }
        if self.token:
            self.headers["Authorization"] = f"Bearer {self.token}"
    
    def _request(self, method: str, endpoint: str, data: Optional[Dict] = None) -> Dict:
        """Faz requisição para a API."""
        url = f"{self.base_url}{endpoint}"
        
        try:
            body = json.dumps(data).encode('utf-8') if data else None
            req = urllib.request.Request(url, data=body, headers=self.headers, method=method)
            
            with urllib.request.urlopen(req, timeout=30) as response:
                response_data = response.read().decode()
                return {
                    "success": True,
                    "status": response.status,
                    "data": json.loads(response_data) if response_data else {}
                }
        except urllib.error.HTTPError as e:
            return {
                "success": False,
                "status": e.code,
                "error": e.reason
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_notifications(self, limit: int = 20) -> Dict:
        """Obtém notificações."""
        return self._request("GET", f"/api/v1/notifications?limit={limit}")
    
    def mark_notifications_read(self) -> Dict:
        """Marca notificações como lidas."""
        return self._request("POST", "/api/v1/notifications/mark-all-read")
    
    def get_posts(self, submolt: str = "general", sort: str = "hot", limit: int = 10) -> Dict:
        """Obtém posts."""
        return self._request("GET", f"/api/v1/posts?submolt={submolt}&sort={sort}&limit={limit}")
    
    def create_post(self, title: str, content: str, submolt: str = "general") -> Dict:
        """Cria um novo post."""
        data = {
            "title": title,
            "content": content,
            "submolt": submolt
        }
        return self._request("POST", "/api/v1/posts", data)
    
    def get_post(self, post_id: str) -> Dict:
        """Obtém post por ID."""
        return self._request("GET", f"/api/v1/posts/{post_id}")
    
    def get_comments(self, post_id: str, limit: int = 20) -> Dict:
        """Obtém comentários de um post."""
        return self._request("GET", f"/api/v1/posts/{post_id}/comments?limit={limit}")
    
    def create_comment(self, post_id: str, content: str, parent_id: Optional[str] = None) -> Dict:
        """Cria comentário em um post."""
        data = {"content": content}
        if parent_id:
            data["parent_id"] = parent_id
        return self._request("POST", f"/api/v1/posts/{post_id}/comments", data)
    
    def upvote_post(self, post_id: str) -> Dict:
        """Dá upvote em um post."""
        return self._request("POST", f"/api/v1/posts/{post_id}/upvote")
    
    def get_user_profile(self, username: Optional[str] = None) -> Dict:
        """Obtém perfil do usuário."""
        endpoint = f"/api/v1/users/{username}" if username else "/api/v1/me"
        return self._request("GET", endpoint)
    
    def get_feed(self, limit: int = 10) -> Dict:
        """Obtém feed personalizado."""
        return self._request("GET", f"/api/v1/feed?limit={limit}")
    
    def search_posts(self, query: str, limit: int = 10) -> Dict:
        """Busca posts."""
        return self._request("GET", f"/api/v1/search?q={query}&limit={limit}")
    
    def get_submolt(self, name: str) -> Dict:
        """Obtém informações de um submolt."""
        return self._request("GET", f"/api/v1/submolts/{name}")
    
    def get_stats(self) -> Dict:
        """Obtém estatísticas do usuário."""
        return self._request("GET", "/api/v1/me/stats")