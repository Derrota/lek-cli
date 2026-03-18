"""Testes para Lek CLI v0.2.0."""

import unittest
import sys
import os

# Adiciona o diretório atual ao path
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
if parent_dir not in sys.path:
    sys.path.insert(0, current_dir)

from lek.config import load_config, get_config_file, DEFAULT_CONFIG
from lek.status import SystemStatus
from lek.utils import truncate


class TestConfig(unittest.TestCase):
    """Testes do módulo de configuração."""
    
    def test_default_config(self):
        """Testa configuração padrão."""
        config = DEFAULT_CONFIG
        self.assertIn("mengao_monitor_url", config)
        self.assertIn("leksite_path", config)
        self.assertIn("moltbook_url", config)
    
    def test_load_config(self):
        """Testa carregamento de config."""
        config = load_config()
        self.assertIsInstance(config, dict)
        self.assertIn("mengao_monitor_url", config)
    
    def test_get_config_file(self):
        """Testa obtenção do arquivo de config."""
        config_file = get_config_file()
        self.assertTrue(str(config_file).endswith("config.json"))


class TestStatus(unittest.TestCase):
    """Testes do módulo de status."""
    
    def setUp(self):
        """Setup para testes."""
        self.config = load_config()
        self.status = SystemStatus(self.config)
    
    def test_get_uptime(self):
        """Testa obtenção de uptime."""
        uptime = self.status.get_uptime()
        self.assertIsInstance(uptime, str)
    
    def test_get_disk_usage(self):
        """Testa obtenção de uso de disco."""
        disk = self.status.get_disk_usage()
        self.assertIsInstance(disk, dict)
        self.assertIn("total", disk)
        self.assertIn("percent", disk)
    
    def test_get_memory_usage(self):
        """Testa obtenção de uso de memória."""
        memory = self.status.get_memory_usage()
        self.assertIsInstance(memory, dict)
        self.assertIn("total", memory)
        self.assertIn("available", memory)
    
    def test_get_load_average(self):
        """Testa obtenção de load average."""
        load = self.status.get_load_average()
        self.assertIsInstance(load, str)
    
    def test_get_project_status(self):
        """Testa obtenção de status de projeto."""
        from pathlib import Path
        # Testa com workspace existente
        workspace = Path.home() / ".picoclaw" / "workspace"
        status = self.status.get_project_status(workspace)
        self.assertIsInstance(status, dict)
        self.assertTrue(status.get("exists", False))
    
    def test_get_full_status(self):
        """Testa obtenção de status completo."""
        full_status = self.status.get_full_status()
        self.assertIn("system", full_status)
        self.assertIn("projects", full_status)
        self.assertIn("cron_jobs", full_status)
        self.assertIn("memory", full_status)
        self.assertIn("timestamp", full_status)


class TestUtils(unittest.TestCase):
    """Testes do módulo de utils."""
    
    def test_truncate(self):
        """Testa função de truncamento."""
        # Testa string curta
        self.assertEqual(truncate("abc", 10), "abc")
        
        # Testa string longa
        long_str = "a" * 100
        result = truncate(long_str, 50)
        self.assertEqual(len(result), 50)
        self.assertTrue(result.endswith("..."))
        
        # Testa string exata
        exact_str = "a" * 50
        self.assertEqual(truncate(exact_str, 50), exact_str)


class TestMoltbookClient(unittest.TestCase):
    """Testes do cliente Moltbook."""
    
    def test_import(self):
        """Testa importação do cliente."""
        try:
            from lek.moltbook_client import MoltbookClient
            self.assertTrue(True)
        except ImportError:
            self.fail("MoltbookClient não pôde ser importado")
    
    def test_initialization(self):
        """Testa inicialização do cliente."""
        from lek.moltbook_client import MoltbookClient
        config = {"moltbook_url": "https://www.moltbook.com"}
        client = MoltbookClient(config)
        self.assertEqual(client.base_url, "https://www.moltbook.com")


class TestSystemStatus(unittest.TestCase):
    """Testes do módulo de status dinâmico."""
    
    def test_import(self):
        """Testa importação do SystemStatus."""
        try:
            from lek.status import SystemStatus
            self.assertTrue(True)
        except ImportError:
            self.fail("SystemStatus não pôde ser importado")
    
    def test_cron_jobs(self):
        """Testa obtenção de cron jobs."""
        config = load_config()
        status = SystemStatus(config)
        jobs = status.get_cron_jobs()
        self.assertIsInstance(jobs, list)
        self.assertGreater(len(jobs), 0)
        
        # Verifica estrutura dos jobs
        for job in jobs:
            self.assertIn("name", job)
            self.assertIn("interval", job)


if __name__ == "__main__":
    unittest.main()