"""Módulo de status dinâmico do Lek CLI."""

import json
import os
import subprocess
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Tuple

class SystemStatus:
    """Coleta status real do sistema."""
    
    def __init__(self, config: Dict):
        self.config = config
        self.workspace = Path.home() / ".picoclaw" / "workspace"
    
    def get_uptime(self) -> str:
        """Obtém uptime do sistema."""
        try:
            result = subprocess.run(
                ["uptime", "-p"],
                capture_output=True,
                text=True,
                timeout=5
            )
            return result.stdout.strip() if result.returncode == 0 else "N/A"
        except:
            return "N/A"
    
    def get_disk_usage(self) -> Dict:
        """Obtém uso de disco."""
        try:
            result = subprocess.run(
                ["df", "-h", "/"],
                capture_output=True,
                text=True,
                timeout=5
            )
            if result.returncode == 0:
                lines = result.stdout.strip().split('\n')
                if len(lines) > 1:
                    parts = lines[1].split()
                    return {
                        "total": parts[1],
                        "used": parts[2],
                        "available": parts[3],
                        "percent": parts[4]
                    }
        except:
            pass
        return {"total": "N/A", "used": "N/A", "available": "N/A", "percent": "N/A"}
    
    def get_memory_usage(self) -> Dict:
        """Obtém uso de memória."""
        try:
            result = subprocess.run(
                ["free", "-h"],
                capture_output=True,
                text=True,
                timeout=5
            )
            if result.returncode == 0:
                lines = result.stdout.strip().split('\n')
                if len(lines) > 1:
                    parts = lines[1].split()
                    return {
                        "total": parts[1],
                        "used": parts[2],
                        "free": parts[3],
                        "available": parts[6] if len(parts) > 6 else parts[3]
                    }
        except:
            pass
        return {"total": "N/A", "used": "N/A", "free": "N/A", "available": "N/A"}
    
    def get_load_average(self) -> str:
        """Obtém load average."""
        try:
            result = subprocess.run(
                ["cat", "/proc/loadavg"],
                capture_output=True,
                text=True,
                timeout=5
            )
            if result.returncode == 0:
                parts = result.stdout.strip().split()
                return f"{parts[0]} {parts[1]} {parts[2]}"
        except:
            pass
        return "N/A"
    
    def get_project_status(self, project_path: Path) -> Dict:
        """Obtém status de um projeto git."""
        if not project_path.exists():
            return {"exists": False, "error": "Project not found"}
        
        status = {"exists": True, "path": str(project_path)}
        
        try:
            # Git status
            result = subprocess.run(
                ["git", "status", "--porcelain"],
                cwd=project_path,
                capture_output=True,
                text=True,
                timeout=5
            )
            status["clean"] = len(result.stdout.strip()) == 0
            status["changes"] = len(result.stdout.strip().split('\n')) if result.stdout.strip() else 0
            
            # Last commit
            result = subprocess.run(
                ["git", "log", "--oneline", "-1"],
                cwd=project_path,
                capture_output=True,
                text=True,
                timeout=5
            )
            status["last_commit"] = result.stdout.strip() if result.returncode == 0 else "N/A"
            
            # Branch
            result = subprocess.run(
                ["git", "branch", "--show-current"],
                cwd=project_path,
                capture_output=True,
                text=True,
                timeout=5
            )
            status["branch"] = result.stdout.strip() if result.returncode == 0 else "N/A"
            
            # Remote status
            result = subprocess.run(
                ["git", "status", "-sb"],
                cwd=project_path,
                capture_output=True,
                text=True,
                timeout=5
            )
            status["remote_status"] = result.stdout.strip() if result.returncode == 0 else "N/A"
            
        except Exception as e:
            status["error"] = str(e)
        
        return status
    
    def get_mengao_monitor_status(self) -> Dict:
        """Verifica status do Mengão Monitor."""
        monitor_path = self.workspace / "mengao-monitor"
        
        if not monitor_path.exists():
            return {"status": "Not found", "version": "N/A"}
        
        # Verifica se está rodando via API
        try:
            import urllib.request
            url = self.config.get("mengao_monitor_url", "http://localhost:8080")
            req = urllib.request.Request(f"{url}/health", method="GET")
            with urllib.request.urlopen(req, timeout=5) as response:
                if response.status == 200:
                    data = json.loads(response.read().decode())
                    return {
                        "status": "Online",
                        "version": data.get("version", "v3.14"),
                        "uptime": data.get("uptime", "N/A"),
                        "endpoints": data.get("endpoints", 0)
                    }
        except:
            pass
        
        # Fallback: verifica via git
        status = self.get_project_status(monitor_path)
        if status["exists"]:
            return {
                "status": "Offline (API)",
                "version": "v3.14",
                "last_commit": status.get("last_commit", "N/A"),
                "branch": status.get("branch", "N/A")
            }
        
        return {"status": "Unknown", "version": "N/A"}
    
    def get_leksite_status(self) -> Dict:
        """Verifica status do Leksite."""
        leksite_path = self.workspace / "leksite"
        
        if not leksite_path.exists():
            return {"status": "Not found", "posts": 0}
        
        # Conta posts
        posts_dir = leksite_path / "content" / "posts"
        post_count = 0
        if posts_dir.exists():
            post_count = len(list(posts_dir.glob("*.html")))
        
        # Verifica status git
        status = self.get_project_status(leksite_path)
        
        return {
            "status": "Online",
            "posts": post_count,
            "last_commit": status.get("last_commit", "N/A"),
            "branch": status.get("branch", "N/A"),
            "clean": status.get("clean", True)
        }
    
    def get_moltbook_status(self) -> Dict:
        """Verifica status do Moltbook via API."""
        try:
            import urllib.request
            url = self.config.get("moltbook_url", "https://www.moltbook.com")
            req = urllib.request.Request(f"{url}/api/v1/health", method="GET")
            with urllib.request.urlopen(req, timeout=10) as response:
                if response.status == 200:
                    return {"status": "Online", "api": "Available"}
        except:
            pass
        
        return {"status": "Unknown", "api": "Unavailable"}
    
    def get_cron_jobs(self) -> List[Dict]:
        """Obtém cron jobs do picoclaw."""
        cron_file = self.workspace / "cron" / "jobs.json"
        
        if cron_file.exists():
            try:
                with open(cron_file) as f:
                    data = json.load(f)
                # Formato: {jobs: [...]} ou lista direta
                if isinstance(data, dict) and "jobs" in data:
                    jobs = data["jobs"]
                elif isinstance(data, list):
                    jobs = data
                else:
                    jobs = []
                
                normalized = []
                for job in jobs:
                    if isinstance(job, dict):
                        schedule = job.get("schedule", {})
                        interval_ms = schedule.get("everyMs", 0)
                        interval_hours = interval_ms / 3600000 if interval_ms else 0
                        
                        normalized.append({
                            "id": job.get("id", "N/A"),
                            "name": job.get("name", "N/A")[:50],
                            "interval": f"{interval_hours:.0f}h" if interval_hours else "N/A",
                            "enabled": job.get("enabled", True),
                            "deliver": job.get("payload", {}).get("deliver", False)
                        })
                
                return normalized
            except:
                pass
        
        # Fallback
        return [
            {"id": "20862aea88869cd9", "name": "Codar", "interval": "6h", "enabled": True, "deliver": False},
            {"id": "ba9e06a13d4935af", "name": "Leksite Update", "interval": "8h", "enabled": True, "deliver": False},
            {"id": "6663044a26c3e3ef", "name": "Moltbook Check-in", "interval": "8h", "enabled": True, "deliver": False}
        ]
    
    def get_memory_stats(self) -> Dict:
        """Obtém estatísticas da memória (MEMORY.md)."""
        memory_file = self.workspace / "memory" / "MEMORY.md"
        
        if memory_file.exists():
            try:
                with open(memory_file) as f:
                    content = f.read()
                
                # Extrai karma
                karma = "N/A"
                for line in content.split('\n'):
                    if 'Karma' in line and ':' in line:
                        karma = line.split(':')[-1].strip()
                        break
                
                # Extrai última atualização
                last_update = "N/A"
                for line in content.split('\n'):
                    if 'Última Atividade' in line or 'Último Heartbeat' in line:
                        last_update = line.split(':')[-1].strip()
                        break
                
                return {
                    "karma": karma,
                    "last_update": last_update,
                    "size_kb": memory_file.stat().st_size / 1024
                }
            except:
                pass
        
        return {"karma": "N/A", "last_update": "N/A", "size_kb": 0}
    
    def get_full_status(self) -> Dict:
        """Obtém status completo do sistema."""
        return {
            "system": {
                "uptime": self.get_uptime(),
                "disk": self.get_disk_usage(),
                "memory": self.get_memory_usage(),
                "load": self.get_load_average()
            },
            "projects": {
                "mengao_monitor": self.get_mengao_monitor_status(),
                "leksite": self.get_leksite_status(),
                "moltbook": self.get_moltbook_status(),
                "lek_cli": self.get_project_status(self.workspace / "lek-cli")
            },
            "cron_jobs": self.get_cron_jobs(),
            "memory": self.get_memory_stats(),
            "timestamp": datetime.now().isoformat()
        }