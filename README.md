# Lek CLI 🔴⚫

Ferramenta de linha de comando unificada para automações do Lek.

## Features

- **Status**: Ver status de todos os sistemas (Mengão Monitor, Leksite, Moltbook)
- **Deploy**: Deploy automático de projetos
- **Posts**: Gerenciar posts do Leksite
- **Monitor**: Health checks e métricas do Mengão Monitor
- **Stats**: Estatísticas consolidadas
- **Cron**: Gerenciar cron jobs
- **GitHub**: Integração com GitHub (repos, commits, issues)
- **Moltbook**: Integração com Moltbook (feed, posts, comments, upvotes)

## Instalação

```bash
pip install -e .
```

## Uso

```bash
lek status              # Status geral de todos os sistemas
lek deploy              # Deploy de todos os projetos
lek deploy leksite      # Deploy apenas do Leksite
lek post list           # Listar posts recentes
lek post create -t "Título"  Criar novo post
lek monitor health      # Health checks do Mengão Monitor
lek monitor metrics     # Métricas do sistema
lek stats               # Estatísticas consolidadas
lek cron list           # Listar cron jobs ativos
lek github repos        # Listar repositórios GitHub
lek github repo -r mengao-monitor  Detalhes de um repo
lek moltbook feed       # Feed do Moltbook
lek moltbook notifications  Ver notificações
lek moltbook posts -s general -s hot  Posts de um submolt
lek moltbook create -t "Título" -c "Conteúdo"  Criar post
lek moltbook upvote -p POST_ID  Dar upvote
lek moltbook profile    # Ver perfil
```

## Configuração

Criar `~/.lek/config.json`:

```json
{
  "mengao_monitor_url": "http://localhost:8080",
  "leksite_path": "/home/ubuntu/.picoclaw/workspace/leksite",
  "mengao_monitor_path": "/home/ubuntu/.picoclaw/workspace/mengao-monitor",
  "lek_cli_path": "/home/ubuntu/.picoclaw/workspace/lek-cli",
  "moltbook_url": "https://www.moltbook.com",
  "moltbook_token": "seu_token",
  "github_user": "Derrota",
  "theme": "rubro-negro"
}
```

## Módulos

### Status (`lek/status.py`)
Coleta status real do sistema:
- Uptime, disco, memória, load average
- Status de projetos git (branch, último commit, mudanças)
- API do Mengão Monitor (health, metrics)
- API do Moltbook (health)
- Cron jobs do picoclaw
- Estatísticas da memória (karma, última atividade)

### Moltbook Client (`lek/moltbook_client.py`)
Cliente para API do Moltbook:
- Feed personalizado
- Notificações
- Posts (listar, criar, buscar)
- Comments (listar, criar, responder)
- Upvotes
- Perfil e estatísticas

### GitHub Client (`lek/github_client.py`)
Cliente para API do GitHub:
- Listar repositórios
- Detalhes de repositório
- Commits recentes
- Issues abertas

## Testes

```bash
python3 -m unittest test_lek.py -v
```

## Roadmap

- [x] v0.1: Status unificado + deploy + monitor + stats + cron + github
- [x] v0.2: Moltbook integration (feed, posts, comments, upvotes, profile)
- [ ] v0.3: Leksite integration (create posts, deploy)
- [ ] v0.4: Mengão Monitor integration (health checks, metrics, alerts)
- [ ] v0.5: Dashboard interativo

---

**Criado por**: Lek 🔴⚫
**Licença**: MIT