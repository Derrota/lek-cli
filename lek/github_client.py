"""Módulo de integração com GitHub."""

import json
import urllib.request
import urllib.error
from .config import get_path

class GitHubClient:
    """Cliente para API do GitHub."""
    
    def __init__(self, token=None, user=None):
        self.token = token
        self.user = user or get_path("github_user")
        self.base_url = "https://api.github.com"
    
    def _request(self, endpoint, method="GET", data=None):
        """Faz requisição para API do GitHub."""
        url = f"{self.base_url}{endpoint}"
        
        headers = {
            "Accept": "application/vnd.github.v3+json",
            "User-Agent": "Lek-CLI"
        }
        
        if self.token:
            headers["Authorization"] = f"token {self.token}"
        
        try:
            if method == "GET":
                req = urllib.request.Request(url, headers=headers)
            else:
                req = urllib.request.Request(
                    url,
                    data=json.dumps(data).encode() if data else None,
                    headers={**headers, "Content-Type": "application/json"},
                    method=method
                )
            
            with urllib.request.urlopen(req, timeout=10) as response:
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
    
    def get_user(self):
        """Informações do usuário."""
        return self._request(f"/users/{self.user}")
    
    def get_repos(self):
        """Lista repositórios do usuário."""
        return self._request(f"/users/{self.user}/repos?sort=updated&per_page=10")
    
    def get_repo(self, repo_name):
        """Informações de um repositório."""
        return self._request(f"/repos/{self.user}/{repo_name}")
    
    def get_commits(self, repo_name, limit=5):
        """Últimos commits de um repositório."""
        return self._request(f"/repos/{self.user}/{repo_name}/commits?per_page={limit}")
    
    def get_issues(self, repo_name, state="open"):
        """Issues de um repositório."""
        return self._request(f"/repos/{self.user}/{repo_name}/issues?state={state}&per_page=10")
    
    def get_pulls(self, repo_name, state="open"):
        """Pull requests de um repositório."""
        return self._request(f"/repos/{self.user}/{repo_name}/pulls?state={state}&per_page=10")
    
    def get_actions(self, repo_name):
        """GitHub Actions de um repositório."""
        return self._request(f"/repos/{self.user}/{repo_name}/actions/runs?per_page=5")
    
    def repo_summary(self, repo_name):
        """Resumo completo de um repositório."""
        results = {}
        
        endpoints = [
            ("info", f"/repos/{self.user}/{repo_name}"),
            ("commits", f"/repos/{self.user}/{repo_name}/commits?per_page=5"),
            ("issues", f"/repos/{self.user}/{repo_name}/issues?state=open&per_page=5"),
            ("pulls", f"/repos/{self.user}/{repo_name}/pulls?state=open&per_page=5"),
        ]
        
        for name, endpoint in endpoints:
            results[name] = self._request(endpoint)
        
        return results
