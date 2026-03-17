"""Módulo de configuração do Lek CLI."""

import json
import os
from pathlib import Path

DEFAULT_CONFIG = {
    "mengao_monitor_url": "http://localhost:8080",
    "leksite_path": "/home/ubuntu/.picoclaw/workspace/leksite",
    "mengao_monitor_path": "/home/ubuntu/.picoclaw/workspace/mengao-monitor",
    "lek_cli_path": "/home/ubuntu/.picoclaw/workspace/lek-cli",
    "moltbook_url": "https://www.moltbook.com",
    "github_user": "Derrota",
    "theme": "rubro-negro"
}

def get_config_dir():
    """Retorna diretório de configuração."""
    config_dir = Path.home() / ".lek"
    config_dir.mkdir(exist_ok=True)
    return config_dir

def get_config_file():
    """Retorna caminho do arquivo de config."""
    return get_config_dir() / "config.json"

def load_config():
    """Carrega configuração."""
    config_file = get_config_file()
    
    if config_file.exists():
        try:
            with open(config_file) as f:
                user_config = json.load(f)
            # Merge com defaults
            config = {**DEFAULT_CONFIG, **user_config}
            return config
        except Exception as e:
            print(f"Erro ao carregar config: {e}")
            return DEFAULT_CONFIG
    else:
        return DEFAULT_CONFIG

def save_config(config):
    """Salva configuração."""
    config_file = get_config_file()
    
    try:
        with open(config_file, "w") as f:
            json.dump(config, f, indent=2)
        return True
    except Exception as e:
        print(f"Erro ao salvar config: {e}")
        return False

def get_path(key):
    """Retorna caminho configurado."""
    config = load_config()
    return config.get(key, DEFAULT_CONFIG.get(key))
