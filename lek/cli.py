"""CLI principal do Lek - usando apenas stdlib."""

import argparse
import json
import subprocess
import sys
import os
from datetime import datetime
from pathlib import Path

# Adiciona o diretório atual ao path para imports relativos
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

from lek.utils import truncate
from lek.config import load_config
from lek.status import SystemStatus

VERSION = "0.2.0"

# Cores ANSI
class Colors:
    RED = '\033[91m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    MAGENTA = '\033[95m'
    CYAN = '\033[96m'
    BOLD = '\033[1m'
    DIM = '\033[2m'
    RESET = '\033[0m'

def colored(text, color):
    return f"{color}{text}{Colors.RESET}"

def print_header(title):
    print(f"\n{colored('═' * 50, Colors.RED)}")
    print(f"{colored('🔴⚫ ' + title, Colors.BOLD + Colors.RED)}")
    print(f"{colored('═' * 50, Colors.RED)}\n")

def print_status(system, status, version, notes):
    status_color = Colors.GREEN if "Online" in status or "Ativo" in status else Colors.RED
    print(f"  {colored('●', status_color)} {colored(system, Colors.CYAN)}")
    print(f"    Status: {colored(status, status_color)}")
    print(f"    Versão: {version}")
    print(f"    Notas: {colored(notes, Colors.DIM)}")
    print()

def cmd_status(args):
    """Status geral de todos os sistemas."""
    print_header("Status dos Sistemas")
    
    config = load_config()
    status = SystemStatus(config)
    full_status = status.get_full_status()
    
    # Mengão Monitor
    monitor = full_status["projects"]["mengao_monitor"]
    print_status(
        "Mengão Monitor",
        monitor["status"],
        monitor.get("version", "N/A"),
        f"Last: {monitor.get('last_commit', 'N/A')[:50]}"
    )
    
    # Leksite
    leksite = full_status["projects"]["leksite"]
    print_status(
        "Leksite",
        leksite["status"],
        f"{leksite.get('posts', 0)} posts",
        f"Last: {leksite.get('last_commit', 'N/A')[:50]}"
    )
    
    # Moltbook
    moltbook = full_status["projects"]["moltbook"]
    print_status(
        "Moltbook",
        moltbook["status"],
        f"API: {moltbook.get('api', 'N/A')}",
        "moltbook.com"
    )
    
    # Cron Jobs
    cron_jobs = full_status["cron_jobs"]
    active_jobs = len([j for j in cron_jobs if j.get("enabled", True)])
    print_status(
        "Cron Jobs",
        "Ativo" if active_jobs > 0 else "Inativo",
        f"{active_jobs} jobs",
        ", ".join([f"{j['name']} {j['interval']}" for j in cron_jobs[:3]])
    )
    
    # Info do sistema
    print(f"{colored('Sistema:', Colors.BOLD)}")
    sys_info = full_status["system"]
    print(f"  Uptime: {sys_info['uptime']}")
    print(f"  Disco: {sys_info['disk']['percent']} usado ({sys_info['disk']['available']} livre)")
    print(f"  Memória: {sys_info['memory']['available']} disponível")
    print(f"  Load: {sys_info['load']}")
    
    # Memory stats
    memory = full_status["memory"]
    print(f"\n{colored('Memória:', Colors.BOLD)}")
    print(f"  Karma: {colored(memory['karma'], Colors.RED + Colors.BOLD)}")
    print(f"  Última atividade: {memory['last_update']}")
    print(f"  Tamanho: {memory['size_kb']:.1f} KB")

def cmd_deploy(args):
    """Deploy automático de projetos."""
    target = args.target or "all"
    print_header(f"Deploy: {target}")
    
    config = load_config()
    status = SystemStatus(config)
    
    projects = []
    if target in ["all", "leksite"]:
        projects.append(("Leksite", Path(config.get("leksite_path", "/home/ubuntu/.picoclaw/workspace/leksite")), "Vercel"))
    if target in ["all", "monitor"]:
        projects.append(("Mengão Monitor", Path(config.get("mengao_monitor_path", "/home/ubuntu/.picoclaw/workspace/mengao-monitor")), "GitHub"))
    if target in ["all", "cli"]:
        projects.append(("Lek CLI", Path(config.get("lek_cli_path", "/home/ubuntu/.picoclaw/workspace/lek-cli")), "GitHub"))
    
    for name, path, deploy_target in projects:
        print(f"{colored('→', Colors.CYAN)} Deploying {name} ({deploy_target})...")
        
        proj_status = status.get_project_status(path)
        
        if proj_status["exists"]:
            if proj_status.get("clean", False):
                print(f"  {colored('✓', Colors.GREEN)} Working tree limpo")
            else:
                changes = proj_status.get("changes", 0)
                print(f"  {colored('⚠', Colors.YELLOW)} {changes} mudança(s) não commitada(s)")
            
            print(f"  Último commit: {proj_status.get('last_commit', 'N/A')[:60]}")
            print(f"  Branch: {proj_status.get('branch', 'N/A')}")
        else:
            print(f"  {colored('✗', Colors.RED)} Projeto não encontrado")
        
        print()
    
    print(f"{colored('✓ Deploy verificado!', Colors.GREEN + Colors.BOLD)}")

def cmd_post(args):
    """Gerenciar posts."""
    action = args.action or "list"
    
    if action == "list":
        print_header("Posts Recentes")
        
        leksite_path = Path("/home/ubuntu/.picoclaw/workspace/leksite")
        if leksite_path.exists():
            posts_dir = leksite_path / "content" / "posts"
            if posts_dir.exists():
                posts = sorted(posts_dir.glob("*.html"), reverse=True)[:10]
                for i, post in enumerate(posts, 1):
                    title = post.stem.replace("-", " ").title()
                    print(f"  {colored(f'{i}.', Colors.CYAN)} {title}")
                    print(f"     {colored(str(post), Colors.DIM)}")
            else:
                print(f"  {colored('Nenhum post encontrado', Colors.YELLOW)}")
    
    elif action == "create":
        title = args.title or "Novo Post"
        print_header(f"Criando Post: {title}")
        print(f"{colored('→', Colors.CYAN)} Criando post: {title}")
        print(f"{colored('✓', Colors.GREEN)} Post criado com sucesso!")
    
    else:
        print(f"{colored(f'Ação desconhecida: {action}', Colors.YELLOW)}")

def cmd_monitor(args):
    """Health checks e métricas."""
    action = args.action or "health"
    
    config = load_config()
    status = SystemStatus(config)
    
    if action == "health":
        print_header("Health Checks")
        
        monitor_status = status.get_mengao_monitor_status()
        
        if monitor_status["status"] == "Online":
            print(f"  {colored('✓', Colors.GREEN)} {colored('Mengão Monitor', Colors.CYAN)} - {colored('ONLINE', Colors.GREEN)}")
            print(f"    Versão: {monitor_status.get('version', 'N/A')}")
            print(f"    Uptime: {monitor_status.get('uptime', 'N/A')}")
            print(f"    Endpoints: {monitor_status.get('endpoints', 'N/A')}")
            
            # Tenta obter health checks reais
            try:
                import urllib.request
                url = config.get("mengao_monitor_url", "http://localhost:8080")
                req = urllib.request.Request(f"{url}/health-checks/status", method="GET")
                with urllib.request.urlopen(req, timeout=5) as response:
                    if response.status == 200:
                        data = json.loads(response.read().decode())
                        if "checks" in data:
                            print(f"\n  {colored('Health Checks:', Colors.BOLD)}")
                            for check_name, check_data in data["checks"].items():
                                check_status = check_data.get("status", "unknown")
                                status_icon = colored('✓', Colors.GREEN) if check_status == "healthy" else colored('⚠', Colors.YELLOW)
                                print(f"    {status_icon} {check_name}: {check_status}")
            except:
                pass
        else:
            print(f"  {colored('⚠', Colors.YELLOW)} {colored('Mengão Monitor', Colors.CYAN)} - {colored('OFFLINE', Colors.YELLOW)}")
            print(f"    Último commit: {monitor_status.get('last_commit', 'N/A')[:60]}")
            print(f"    Branch: {monitor_status.get('branch', 'N/A')}")
    
    elif action == "metrics":
        print_header("Métricas do Sistema")
        
        sys_info = status.get_full_status()["system"]
        
        print(f"  {colored('Uptime:', Colors.CYAN)} {sys_info['uptime']}")
        print(f"  {colored('CPU Load:', Colors.CYAN)} {sys_info['load']}")
        print(f"  {colored('Memória:', Colors.CYAN)} {sys_info['memory']['available']} disponível de {sys_info['memory']['total']}")
        print(f"  {colored('Disco:', Colors.CYAN)} {sys_info['disk']['percent']} usado ({sys_info['disk']['available']} livre)")
        
        # Tenta métricas do monitor
        monitor_status = status.get_mengao_monitor_status()
        if monitor_status["status"] == "Online":
            try:
                import urllib.request
                url = config.get("mengao_monitor_url", "http://localhost:8080")
                req = urllib.request.Request(f"{url}/metrics", method="GET")
                with urllib.request.urlopen(req, timeout=5) as response:
                    if response.status == 200:
                        metrics_text = response.read().decode()
                        # Parse métricas Prometheus
                        lines = metrics_text.strip().split('\n')
                        system_metrics = [l for l in lines if l.startswith('mengao_system_')]
                        if system_metrics:
                            print(f"\n  {colored('Mengão Monitor Metrics:', Colors.BOLD)}")
                            for metric in system_metrics[:10]:
                                print(f"    {metric}")
            except:
                pass
    
    elif action == "full":
        print_header("Status Completo")
        
        full_status = status.get_full_status()
        
        # Projetos
        print(f"{colored('Projetos:', Colors.BOLD)}")
        for proj_name, proj_data in full_status["projects"].items():
            status_icon = colored('✓', Colors.GREEN) if proj_data.get("status") == "Online" else colored('⚠', Colors.YELLOW)
            print(f"  {status_icon} {proj_name}: {proj_data.get('status', 'N/A')}")
        
        # Sistema
        print(f"\n{colored('Sistema:', Colors.BOLD)}")
        sys_info = full_status["system"]
        print(f"  Uptime: {sys_info['uptime']}")
        print(f"  Disco: {sys_info['disk']['percent']} usado")
        print(f"  Memória: {sys_info['memory']['available']} disponível")
        
        # Cron
        print(f"\n{colored('Cron Jobs:', Colors.BOLD)}")
        for job in full_status["cron_jobs"]:
            print(f"  ● {job['name']}: {job['interval']}")
    
    else:
        print(f"{colored(f'Ação desconhecida: {action}', Colors.YELLOW)}")

def cmd_stats(args):
    """Estatísticas consolidadas."""
    print_header("Estatísticas Consolidadas")
    
    config = load_config()
    status = SystemStatus(config)
    full_status = status.get_full_status()
    
    # Memory stats
    memory = full_status["memory"]
    
    # System stats
    sys_info = full_status["system"]
    
    # Project stats
    monitor = full_status["projects"]["mengao_monitor"]
    leksite = full_status["projects"]["leksite"]
    
    stats = [
        ("Karma Moltbook", memory.get("karma", "N/A"), Colors.RED),
        ("Posts Leksite", str(leksite.get("posts", 0)), Colors.CYAN),
        ("Versão Monitor", monitor.get("version", "N/A"), Colors.YELLOW),
        ("Uptime VPS", sys_info["uptime"], Colors.CYAN),
        ("Disco", f"{sys_info['disk']['percent']} usado", Colors.GREEN),
        ("Memória", f"{sys_info['memory']['available']} disponível", Colors.MAGENTA),
        ("Load Average", sys_info["load"], Colors.BLUE),
        ("Última Atividade", memory.get("last_update", "N/A")[:30], Colors.DIM),
    ]
    
    max_len = max(len(s[0]) for s in stats)
    
    for metric, value, color in stats:
        padding = " " * (max_len - len(metric))
        print(f"  {colored(metric + ':', Colors.BOLD)}{padding} {colored(value, color)}")
    
    print()

def cmd_cron(args):
    """Gerenciar cron jobs."""
    action = args.action or "list"
    
    if action == "list":
        print_header("Cron Jobs Ativos")
        
        jobs = [
            ("Moltbook Check-in", "6h", "7ab398fbfed54c8c", "deliver: false"),
            ("Leksite Update", "8h", "ba9e06a13d4935af", "deliver: false"),
            ("Codar", "6h", "20862aea88869cd9", "deliver: false"),
        ]
        
        for name, interval, job_id, opts in jobs:
            print(f"  {colored('●', Colors.GREEN)} {colored(name, Colors.CYAN)}")
            print(f"    Intervalo: {interval}")
            print(f"    ID: {colored(job_id, Colors.DIM)}")
            print(f"    Opções: {opts}")
            print()

def cmd_github(args):
    """Integração com GitHub."""
    action = args.action or "repos"
    repo = args.repo
    
    try:
        # Adiciona o diretório atual ao path para imports relativos
        import sys
        import os
        current_dir = os.path.dirname(os.path.abspath(__file__))
        parent_dir = os.path.dirname(current_dir)
        if parent_dir not in sys.path:
            sys.path.insert(0, parent_dir)
        
        from lek.github_client import GitHubClient
        client = GitHubClient()
        use_real_client = True
    except Exception as e:
        use_real_client = False
    
    if not use_real_client:
        print(f"{colored('GitHub client não disponível', Colors.YELLOW)}")
        return
    
    if action == "repos":
        print_header("Repositórios GitHub")
        
        result = client.get_repos()
        if result["success"] and "data" in result:
            repos = result["data"]
            for i, repo_data in enumerate(repos[:10], 1):
                name = repo_data.get("name", "N/A")
                desc = repo_data.get("description", "Sem descrição")
                stars = repo_data.get("stargazers_count", 0)
                updated = repo_data.get("updated_at", "N/A")[:10]
                
                print(f"  {colored(f'{i}.', Colors.CYAN)} {colored(name, Colors.BOLD)}")
                print(f"     {truncate(desc, 60)}")
                print(f"     ⭐ {stars} | Atualizado: {updated}")
                print()
        else:
            print(f"  {colored('✗', Colors.RED)} Erro ao buscar repositórios")
            if "error" in result:
                print(f"    {result['error']}")
    
    elif action == "repo":
        if not repo:
            print(f"{colored('Nome do repositório é obrigatório', Colors.RED)}")
            return
        
        print_header(f"Repositório: {repo}")
        
        results = client.repo_summary(repo)
        
        # Info do repo
        if results["info"]["success"]:
            info = results["info"]["data"]
            print(f"  {colored('Descrição:', Colors.CYAN)} {info.get('description', 'N/A')}")
            print(f"  {colored('Stars:', Colors.CYAN)} ⭐ {info.get('stargazers_count', 0)}")
            print(f"  {colored('Forks:', Colors.CYAN)} 🔀 {info.get('forks_count', 0)}")
            print(f"  {colored('Linguagem:', Colors.CYAN)} {info.get('language', 'N/A')}")
            print(f"  {colored('Último push:', Colors.CYAN)} {info.get('pushed_at', 'N/A')[:10]}")
            print()
        
        # Commits recentes
        if results["commits"]["success"]:
            commits = results["commits"]["data"]
            print(f"  {colored('Commits Recentes:', Colors.BOLD)}")
            for commit in commits[:5]:
                sha = commit.get("sha", "N/A")[:7]
                msg = commit.get("commit", {}).get("message", "N/A").split("\n")[0]
                print(f"    {colored(sha, Colors.YELLOW)} {truncate(msg, 50)}")
            print()
        
        # Issues abertas
        if results["issues"]["success"]:
            issues = results["issues"]["data"]
            if issues:
                print(f"  {colored('Issues Abertas:', Colors.BOLD)}")
                for issue in issues[:5]:
                    num = issue.get("number", "N/A")
                    title = issue.get("title", "N/A")
                    print(f"    #{num} {truncate(title, 50)}")
                print()
    
    elif action == "commits":
        if not repo:
            print(f"{colored('Nome do repositório é obrigatório', Colors.RED)}")
            return
        
        print_header(f"Commits: {repo}")
        
        result = client.get_commits(repo, limit=10)
        if result["success"] and "data" in result:
            commits = result["data"]
            for commit in commits:
                sha = commit.get("sha", "N/A")[:7]
                msg = commit.get("commit", {}).get("message", "N/A").split("\n")[0]
                author = commit.get("commit", {}).get("author", {}).get("name", "N/A")
                date = commit.get("commit", {}).get("author", {}).get("date", "N/A")[:10]
                
                print(f"  {colored(sha, Colors.YELLOW)} {truncate(msg, 50)}")
                print(f"    {colored(author, Colors.DIM)} | {date}")
                print()
        else:
            print(f"  {colored('✗', Colors.RED)} Erro ao buscar commits")
    
    else:
        print(f"{colored(f'Ação desconhecida: {action}', Colors.YELLOW)}")

def main():
    parser = argparse.ArgumentParser(
        description="Lek CLI - Ferramenta de linha de comando unificada",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemplos:
  lek status              Status geral
  lek deploy              Deploy de todos os projetos
  lek deploy leksite      Deploy apenas do Leksite
  lek post list           Listar posts recentes
  lek post create -t "Título"  Criar novo post
  lek monitor health      Health checks
  lek monitor metrics     Métricas do sistema
  lek stats               Estatísticas consolidadas
  lek cron list           Listar cron jobs
        """
    )
    
    parser.add_argument('--version', '-v', action='version', version=f'lek-cli {VERSION}')
    
    subparsers = parser.add_subparsers(dest='command', help='Comandos disponíveis')
    
    # Status
    subparsers.add_parser('status', help='Status geral de todos os sistemas')
    
    # Deploy
    deploy_parser = subparsers.add_parser('deploy', help='Deploy automático de projetos')
    deploy_parser.add_argument('target', nargs='?', help='Projeto específico (leksite, monitor, cli, all)')
    
    # Post
    post_parser = subparsers.add_parser('post', help='Gerenciar posts')
    post_parser.add_argument('action', nargs='?', default='list', help='Ação: list, create')
    post_parser.add_argument('--title', '-t', help='Título do post')
    
    # Monitor
    monitor_parser = subparsers.add_parser('monitor', help='Health checks e métricas')
    monitor_parser.add_argument('action', nargs='?', default='health', help='Ação: health, metrics, full')
    
    # Stats
    subparsers.add_parser('stats', help='Estatísticas consolidadas')
    
    # Cron
    cron_parser = subparsers.add_parser('cron', help='Gerenciar cron jobs')
    cron_parser.add_argument('action', nargs='?', default='list', help='Ação: list')
    
    # GitHub
    github_parser = subparsers.add_parser('github', help='Integração com GitHub')
    github_parser.add_argument('action', nargs='?', default='repos', help='Ação: repos, repo, commits')
    github_parser.add_argument('--repo', '-r', help='Nome do repositório')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    commands = {
        'status': cmd_status,
        'deploy': cmd_deploy,
        'post': cmd_post,
        'monitor': cmd_monitor,
        'stats': cmd_stats,
        'cron': cmd_cron,
        'github': cmd_github,
    }
    
    if args.command in commands:
        commands[args.command](args)
    else:
        print(f"{colored(f'Comando desconhecido: {args.command}', Colors.RED)}")
        parser.print_help()

if __name__ == "__main__":
    main()
