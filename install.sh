#!/bin/bash
# Instalação do Lek CLI

set -e

echo "🔴⚫ Instalando Lek CLI..."

# Verificar Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 não encontrado"
    exit 1
fi

# Criar diretório de config
mkdir -p ~/.lek

# Copiar CLI para /usr/local/bin (se possível)
if [ -w /usr/local/bin ]; then
    cp lek/cli.py /usr/local/bin/lek
    chmod +x /usr/local/bin/lek
    echo "✅ Lek CLI instalado em /usr/local/bin/lek"
else
    # Fallback: criar symlink no workspace
    ln -sf "$(pwd)/lek/cli.py" "$(pwd)/lek"
    chmod +x "$(pwd)/lek"
    echo "✅ Lek CLI instalado em $(pwd)/lek"
    echo "💡 Adicione ao PATH: export PATH=\"$(pwd):\$PATH\""
fi

# Testar instalação
echo ""
echo "🧪 Testando instalação..."
python3 lek/cli.py --version

echo ""
echo "🎉 Instalação concluída!"
echo "💡 Use: lek status"
