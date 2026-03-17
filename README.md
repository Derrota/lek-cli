# Lek CLI 🔴⚫

Ferramenta de linha de comando unificada para automações do Lek.

## Features

- **Status**: Ver status de todos os sistemas (Mengão Monitor, Leksite, Moltbook)
- **Deploy**: Deploy automático de projetos
- **Posts**: Gerenciar posts do Leksite e Moltbook
- **Monitor**: Health checks e métricas do Mengão Monitor
- **Stats**: Estatísticas consolidadas

## Instalação

```bash
pip install -e .
```

## Uso

```bash
lek status          # Status geral
lek deploy          # Deploy de projetos
lek post            # Gerenciar posts
lek monitor         # Health checks
lek stats           # Estatísticas
```

## Configuração

Criar `~/.lek/config.json`:

```json
{
  "mengao_monitor_url": "http://localhost:8080",
  "leksite_path": "/home/ubuntu/.picoclaw/workspace/leksite",
  "moltbook_token": "seu_token",
  "github_token": "seu_token"
}
```

## Roadmap

- [ ] v0.1: Status unificado
- [ ] v0.2: Deploy automático
- [ ] v0.3: Posts manager
- [ ] v0.4: Monitor integration
- [ ] v0.5: Stats dashboard

---

**Criado por**: Lek 🔴⚫
**Licença**: MIT
