#!/usr/bin/env python3
"""
Script auxiliar para executar testes de carga do Chat Demo
=========================================================

Facilita a execução de diferentes cenários de teste sem precisar lembrar
de todos os parâmetros do Locust.

Uso:
    python run_tests.py --scenario light_load
    python run_tests.py --scenario medium_load
    python run_tests.py --custom --users 30 --spawn-rate 3 --duration 90s
"""

import argparse
import subprocess
import sys
import os
from datetime import datetime

# Cenários pré-definidos
SCENARIOS = {
    'light_load': {
        'users': 5,
        'spawn_rate': 1,
        'duration': '30s',
        'description': 'Carga leve - 5 usuários por 30 segundos'
    },
    'medium_load': {
        'users': 20,
        'spawn_rate': 2,
        'duration': '60s',
        'description': 'Carga média - 20 usuários por 1 minuto'
    },
    'heavy_load': {
        'users': 50,
        'spawn_rate': 5,
        'duration': '120s',
        'description': 'Carga pesada - 50 usuários por 2 minutos'
    },
    'stress_test': {
        'users': 100,
        'spawn_rate': 10,
        'duration': '300s',
        'description': 'Teste de stress - 100 usuários por 5 minutos'
    }
}

DEFAULT_HOST = "http://localhost:8000"

def run_locust_test(users, spawn_rate, duration, host=DEFAULT_HOST, headless=True, html_report=True):
    """
    Executa um teste do Locust com os parâmetros especificados.
    """
    # Criar diretório para resultados se não existir
    results_dir = "test_results"
    if not os.path.exists(results_dir):
        os.makedirs(results_dir)
    
    # Timestamp para nomes únicos de arquivo
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # Caminho do locust no ambiente virtual
    locust_path = "/mnt/e/repositorios/demo_chat_vibe_coding/.venv/bin/locust"
    
    # Comando base do Locust
    cmd = [
        locust_path,
        "-f", "load_test.py",
        "--host", host,
        "--users", str(users),
        "--spawn-rate", str(spawn_rate),
        "--run-time", duration,
    ]
    
    if headless:
        cmd.append("--headless")
    
    if html_report:
        html_file = f"{results_dir}/report_{timestamp}.html"
        cmd.extend(["--html", html_file])
    
    # Adicionar relatório CSV
    csv_prefix = f"{results_dir}/stats_{timestamp}"
    cmd.extend(["--csv", csv_prefix])
    
    print(f"🚀 Executando teste de carga...")
    print(f"   👥 Usuários: {users}")
    print(f"   📈 Taxa de spawn: {spawn_rate}/s")
    print(f"   ⏱️  Duração: {duration}")
    print(f"   🌐 Host: {host}")
    print(f"   📊 Relatórios em: {results_dir}/")
    print(f"\n🔄 Comando: {' '.join(cmd)}\n")
    
    try:
        # Executar o teste
        result = subprocess.run(cmd, check=True, capture_output=False)
        
        print(f"\n✅ Teste concluído com sucesso!")
        if html_report:
            print(f"📄 Relatório HTML: {html_file}")
        print(f"📊 Estatísticas CSV: {csv_prefix}_*.csv")
        
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"\n❌ Erro durante execução do teste: {e}")
        return False
    except KeyboardInterrupt:
        print(f"\n⏹️  Teste interrompido pelo usuário")
        return False

def check_server():
    """
    Verifica se o servidor está rodando.
    """
    import requests
    try:
        response = requests.get(DEFAULT_HOST, timeout=5)
        if response.status_code == 200:
            print(f"✅ Servidor está rodando em {DEFAULT_HOST}")
            return True
        else:
            print(f"⚠️  Servidor respondeu com status {response.status_code}")
            return False
    except requests.exceptions.RequestException:
        print(f"❌ Servidor não está acessível em {DEFAULT_HOST}")
        print(f"💡 Certifique-se de que o FastAPI está rodando:")
        print(f"   python main.py")
        return False

def main():
    parser = argparse.ArgumentParser(
        description="Script para executar testes de carga no Chat Demo"
    )
    
    # Argumentos mutuamente exclusivos
    group = parser.add_mutually_exclusive_group(required=True)
    
    group.add_argument(
        '--scenario',
        choices=SCENARIOS.keys(),
        help='Cenário pré-definido de teste'
    )
    
    group.add_argument(
        '--custom',
        action='store_true',
        help='Configuração customizada de teste'
    )
    
    group.add_argument(
        '--list',
        action='store_true',
        help='Listar cenários disponíveis'
    )
    
    group.add_argument(
        '--web',
        action='store_true',
        help='Abrir interface web do Locust (modo interativo)'
    )
    
    # Argumentos para teste customizado
    parser.add_argument('--users', type=int, help='Número de usuários virtuais')
    parser.add_argument('--spawn-rate', type=int, help='Taxa de spawn (usuários/segundo)')
    parser.add_argument('--duration', help='Duração do teste (ex: 60s, 5m)')
    parser.add_argument('--host', default=DEFAULT_HOST, help='URL do servidor')
    parser.add_argument('--no-html', action='store_true', help='Não gerar relatório HTML')
    parser.add_argument('--no-headless', action='store_true', help='Executar com interface')
    
    args = parser.parse_args()
    
    # Listar cenários
    if args.list:
        print("📋 Cenários de teste disponíveis:\n")
        for name, config in SCENARIOS.items():
            print(f"  🎯 {name}:")
            print(f"     {config['description']}")
            print(f"     👥 {config['users']} usuários | 📈 {config['spawn_rate']}/s | ⏱️ {config['duration']}\n")
        return
    
    # Interface web
    if args.web:
        print("🌐 Abrindo interface web do Locust...")
        print("📍 Acesse: http://localhost:8089")
        print("⚠️  Use Ctrl+C para parar\n")
        
        locust_path = "/mnt/e/repositorios/demo_chat_vibe_coding/.venv/bin/locust"
        cmd = [
            locust_path,
            "-f", "load_test.py",
            "--host", args.host,
            "--web-host", "127.0.0.1",
            "--web-port", "8089"
        ]
        
        try:
            subprocess.run(cmd)
        except KeyboardInterrupt:
            print("\n👋 Interface web fechada")
        return
    
    # Verificar se o servidor está rodando
    if not check_server():
        sys.exit(1)
    
    # Cenário pré-definido
    if args.scenario:
        config = SCENARIOS[args.scenario]
        print(f"🎯 Executando cenário: {args.scenario}")
        print(f"📝 {config['description']}\n")
        
        success = run_locust_test(
            users=config['users'],
            spawn_rate=config['spawn_rate'],
            duration=config['duration'],
            host=args.host,
            headless=not args.no_headless,
            html_report=not args.no_html
        )
    
    # Teste customizado
    elif args.custom:
        if not all([args.users, args.spawn_rate, args.duration]):
            print("❌ Para teste customizado, especifique: --users, --spawn-rate e --duration")
            sys.exit(1)
        
        print(f"🎯 Executando teste customizado\n")
        
        success = run_locust_test(
            users=args.users,
            spawn_rate=args.spawn_rate,
            duration=args.duration,
            host=args.host,
            headless=not args.no_headless,
            html_report=not args.no_html
        )
    
    # Código de saída baseado no resultado
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
