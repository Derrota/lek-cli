"""Testes para o Lek CLI."""

import unittest
import sys
import os

# Adiciona o diretório pai ao path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from lek.config import load_config, save_config, get_config_file
from lek.utils import run_command, get_git_status, truncate

class TestConfig(unittest.TestCase):
    """Testes do módulo de configuração."""
    
    def test_load_default_config(self):
        """Testa carregamento de config padrão."""
        config = load_config()
        self.assertIn("mengao_monitor_url", config)
        self.assertIn("leksite_path", config)
        self.assertIn("theme", config)
        self.assertEqual(config["theme"], "rubro-negro")
    
    def test_save_and_load_config(self):
        """Testa salvamento e carregamento de config."""
        test_config = {
            "test_key": "test_value",
            "theme": "azul"  # valor diferente do padrão
        }
        
        # Salva config de teste
        save_config(test_config)
        
        # Carrega e verifica
        loaded = load_config()
        self.assertEqual(loaded["test_key"], "test_value")
        self.assertEqual(loaded["theme"], "azul")
        
        # Limpa config de teste
        config_file = get_config_file()
        if config_file.exists():
            config_file.unlink()

class TestUtils(unittest.TestCase):
    """Testes do módulo de utilitários."""
    
    def test_run_command_success(self):
        """Testa execução de comando bem-sucedido."""
        result = run_command("echo 'hello'")
        self.assertTrue(result["success"])
        self.assertEqual(result["stdout"], "hello")
    
    def test_run_command_failure(self):
        """Testa execução de comando com falha."""
        result = run_command("command_not_exist_12345")
        self.assertFalse(result["success"])
    
    def test_truncate(self):
        """Testa truncamento de texto."""
        short_text = "Hello"
        long_text = "This is a very long text that should be truncated because it exceeds the maximum length"
        
        self.assertEqual(truncate(short_text, 10), "Hello")
        self.assertEqual(truncate(long_text, 20), "This is a very lo...")
    
    def test_get_git_status(self):
        """Testa obtenção de status git."""
        # Testa com diretório que não existe
        status = get_git_status("/path/that/does/not/exist")
        self.assertFalse(status["exists"])

class TestCLI(unittest.TestCase):
    """Testes básicos do CLI."""
    
    def test_version(self):
        """Testa flag de versão."""
        from lek.cli import VERSION
        self.assertEqual(VERSION, "0.1.0")

if __name__ == "__main__":
    unittest.main()
