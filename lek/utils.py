"""Utilitários do Lek CLI."""

import subprocess
import os
from pathlib import Path

def run_command(cmd, cwd=None, capture=True):
    """Executa comando e retorna resultado."""
    try:
        if capture:
            result = subprocess.run(
                cmd,
                shell=True,
                cwd=cwd,
                capture_output=True,
                text=True
            )
            return {
                "success": result.returncode == 0,
                "stdout": result.stdout.strip(),
                "stderr": result.stderr.strip(),
                "returncode": result.returncode
            }
        else:
            result = subprocess.run(cmd, shell=True, cwd=cwd)
            return {
                "success": result.returncode == 0,
                "returncode": result.returncode
            }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }

def get_git_status(path):
    """Retorna status do git em um diretório."""
    if not os.path.exists(path):
        return {"exists": False}
    
    status = run_command("git status --porcelain", cwd=path)
    log = run_command("git log --oneline -1", cwd=path)
    branch = run_command("git branch --show-current", cwd=path)
    
    return {
        "exists": True,
        "clean": not status["stdout"],
        "last_commit": log["stdout"] if log["success"] else "N/A",
        "branch": branch["stdout"] if branch["success"] else "N/A",
        "changes": status["stdout"].split("\n") if status["stdout"] else []
    }

def get_system_info():
    """Retorna informações do sistema."""
    info = {}
    
    # Uptime
    result = run_command("uptime -p")
    if result["success"]:
        info["uptime"] = result["stdout"]
    
    # Disco
    result = run_command("df -h / | tail -1 | awk '{print $5}'")
    if result["success"]:
        info["disk_usage"] = result["stdout"]
    
    # Memória
    result = run_command("free -h | grep Mem | awk '{print $7}'")
    if result["success"]:
        info["memory_available"] = result["stdout"]
    
    # Load average
    result = run_command("cat /proc/loadavg | awk '{print $1, $2, $3}'")
    if result["success"]:
        info["load_avg"] = result["stdout"]
    
    return info

def format_bytes(bytes_val):
    """Formata bytes para formato legível."""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if bytes_val < 1024.0:
            return f"{bytes_val:.1f}{unit}"
        bytes_val /= 1024.0
    return f"{bytes_val:.1f}TB"

def truncate(text, max_len=50):
    """Trunca texto se necessário."""
    if text is None:
        return "N/A"
    if len(text) <= max_len:
        return text
    return text[:max_len-3] + "..."
