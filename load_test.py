"""
Script de Teste de Carga para Chat Demo usando Locust
=====================================================

Este script simula o comportamento realista de usuários no chat:
- Polling contínuo de mensagens (GET /messages a cada 0.5s)
- Envio de mensagens aleatórias (POST /messages a cada 3-5s)
- Acesso à página inicial (GET / a cada 20s)

Uso:
    locust -f load_test.py --host=http://localhost:8000

Para interface web:
    locust -f load_test.py --host=http://localhost:8000 --web-host=127.0.0.1 --web-port=8089

Para teste headless:
    locust -f load_test.py --host=http://localhost:8000 --users=10 --spawn-rate=2 --run-time=60s --headless
"""

import random
import time
import json
from locust import HttpUser, task, between
from locust.exception import StopUser

# ==========================================
# CONFIGURAÇÕES DO TESTE
# ==========================================

# URLs dos endpoints (configuráveis)
ENDPOINTS = {
    'index': '/',
    'messages': '/messages'
}

# Configurações de timing
TIMING = {
    'polling_interval': 0.5,      # Polling a cada 0.5 segundos
    'message_interval': (3, 5),   # Enviar mensagem entre 3-5 segundos
    'index_interval': 20          # Acessar index a cada 20 segundos
}

# Pool de nomes de usuários para simulação
USER_NAMES = [
    "Ana", "Bruno", "Carla", "Diego", "Elena", "Felipe", "Gabriela", "Hugo",
    "Isabela", "João", "Karla", "Lucas", "Maria", "Nicolas", "Olivia", "Pedro",
    "Quezia", "Rafael", "Sofia", "Thiago", "Ursula", "Victor", "Wanda", "Xavier",
    "Yasmin", "Zeca", "Alice", "Bernardo", "Camila", "Daniel", "Eduarda", "Fabio",
    "Giovanna", "Henrique", "Ingrid", "Jorge", "Karina", "Leonardo", "Mariana",
    "Nathan", "Otavio", "Patricia", "Quintino", "Roberta", "Samuel", "Tatiana"
]

# Pool de mensagens para simulação
MESSAGE_TEMPLATES = [
    "Olá pessoal! Como vocês estão?",
    "Que bom estar aqui no chat! 😊",
    "Alguém mais está testando o sistema?",
    "Este teste de carga está interessante!",
    "O chat está funcionando muito bem!",
    "Quantas pessoas temos online agora?",
    "A interface ficou muito bonita!",
    "Locust é uma ferramenta incrível para testes!",
    "O backend está respondendo rapidamente!",
    "Vamos ver como o sistema se comporta com carga!",
    "FastAPI + Locust = combinação perfeita!",
    "Polling em tempo real funcionando! 🚀",
    "Sistema de chat demo muito bem implementado!",
    "TailwindCSS deixou tudo muito elegante!",
    "Teste de stress em andamento...",
    "Múltiplos usuários simultâneos testando!",
    "A arquitetura está muito sólida!",
    "Parabéns pela implementação! 👏",
    "Chat em tempo real sem WebSockets!",
    "Usando apenas HTTP polling tradicional!"
]


class ChatUser(HttpUser):
    """
    Classe que simula um usuário do chat.
    
    Cada instância representa um usuário virtual que:
    - Faz polling contínuo de mensagens
    - Envia mensagens periodicamente
    - Acessa a página inicial ocasionalmente
    """
    
    # Tempo de espera entre tarefas (não usado pois temos polling contínuo)
    wait_time = between(1, 2)
    
    def on_start(self):
        """
        Executado quando o usuário virtual é criado.
        Inicializa o estado do usuário.
        """
        # Gerar nome de usuário único
        self.username = random.choice(USER_NAMES) + f"_{random.randint(1000, 9999)}"
        
        # Contadores para controle de timing
        self.last_message_time = 0
        self.last_index_access_time = 0
        self.message_count = 0
        
        # Log do início da simulação
        print(f"👤 Usuário {self.username} iniciou simulação")
        
        # Primeira requisição: acessar a página inicial
        self.access_index()
    
    def on_stop(self):
        """
        Executado quando o usuário virtual para.
        """
        print(f"👋 Usuário {self.username} finalizou (mensagens enviadas: {self.message_count})")
    
    @task(80)  # 80% das tarefas serão polling
    def poll_messages(self):
        """
        Faz polling contínuo das mensagens.
        Simula o comportamento do frontend que busca mensagens a cada 0.5s.
        """
        with self.client.get(
            ENDPOINTS['messages'],
            name="Polling - GET /messages",
            catch_response=True
        ) as response:
            if response.status_code == 200:
                try:
                    data = response.json()
                    messages = data.get('messages', [])
                    # Log ocasional para debug
                    if random.random() < 0.01:  # 1% chance de log
                        print(f"📥 {self.username}: {len(messages)} mensagens no chat")
                    response.success()
                except json.JSONDecodeError:
                    response.failure("Resposta não é JSON válido")
            else:
                response.failure(f"Status code não esperado: {response.status_code}")
    
    @task(15)  # 15% das tarefas serão envio de mensagens
    def send_message(self):
        """
        Envia uma mensagem para o chat.
        Respeita o intervalo de 3-5 segundos entre mensagens.
        """
        current_time = time.time()
        
        # Verificar se é hora de enviar uma mensagem
        if (current_time - self.last_message_time) >= random.uniform(*TIMING['message_interval']):
            message_content = random.choice(MESSAGE_TEMPLATES)
            
            payload = {
                "user": self.username,
                "content": message_content
            }
            
            with self.client.post(
                ENDPOINTS['messages'],
                json=payload,
                name="Envio - POST /messages",
                catch_response=True
            ) as response:
                if response.status_code == 200:
                    try:
                        data = response.json()
                        if data.get('status') == 'success':
                            self.message_count += 1
                            self.last_message_time = current_time
                            print(f"💬 {self.username}: Mensagem #{self.message_count} enviada")
                            response.success()
                        else:
                            response.failure("Status de resposta não é 'success'")
                    except json.JSONDecodeError:
                        response.failure("Resposta não é JSON válido")
                else:
                    response.failure(f"Status code não esperado: {response.status_code}")
    
    @task(5)  # 5% das tarefas serão acesso ao index
    def access_index(self):
        """
        Acessa a página inicial do chat.
        Simula usuários recarregando a página ou abrindo novas abas.
        """
        current_time = time.time()
        
        # Verificar se é hora de acessar o index (a cada 20 segundos)
        if (current_time - self.last_index_access_time) >= TIMING['index_interval']:
            with self.client.get(
                ENDPOINTS['index'],
                name="Acesso - GET /",
                catch_response=True
            ) as response:
                if response.status_code == 200:
                    if "Chat App" in response.text:
                        self.last_index_access_time = current_time
                        if random.random() < 0.1:  # 10% chance de log
                            print(f"🏠 {self.username}: Acessou página inicial")
                        response.success()
                    else:
                        response.failure("Conteúdo da página não contém 'Chat App'")
                else:
                    response.failure(f"Status code não esperado: {response.status_code}")


# ==========================================
# CONFIGURAÇÕES AVANÇADAS DO LOCUST
# ==========================================

class ChatUserAdvanced(ChatUser):
    """
    Versão avançada do usuário de chat com comportamentos mais realistas.
    """
    
    def on_start(self):
        super().on_start()
        
        # Simular diferentes padrões de uso
        self.user_behavior = random.choice(['casual', 'active', 'lurker'])
        
        # Ajustar comportamento baseado no tipo de usuário
        if self.user_behavior == 'casual':
            self.message_frequency_multiplier = 1.0
        elif self.user_behavior == 'active':
            self.message_frequency_multiplier = 0.7  # Mais frequente
        else:  # lurker
            self.message_frequency_multiplier = 2.0  # Menos frequente
        
        print(f"🎭 {self.username} é um usuário {self.user_behavior}")
    
    @task(75)
    def poll_messages_advanced(self):
        """Polling com comportamento mais realista."""
        super().poll_messages()
        
        # Lurkers fazem menos polling
        if self.user_behavior == 'lurker' and random.random() < 0.3:
            import time
            time.sleep(0.2)  # Pequena pausa adicional
    
    @task(20)
    def send_message_advanced(self):
        """Envio de mensagens com padrões comportamentais."""
        # Ajustar timing baseado no comportamento do usuário
        adjusted_interval = (
            TIMING['message_interval'][0] * self.message_frequency_multiplier,
            TIMING['message_interval'][1] * self.message_frequency_multiplier
        )
        
        current_time = time.time()
        
        if (current_time - self.last_message_time) >= random.uniform(*adjusted_interval):
            # Lurkers raramente enviam mensagens
            if self.user_behavior == 'lurker' and random.random() < 0.7:
                return
            
            super().send_message()


# ==========================================
# EVENTOS E RELATÓRIOS CUSTOMIZADOS
# ==========================================

from locust import events

@events.test_start.add_listener
def on_test_start(environment, **kwargs):
    """Executado no início do teste."""
    print("\n" + "="*60)
    print("🚀 TESTE DE CARGA DO CHAT DEMO INICIADO")
    print("="*60)
    print(f"📊 Configurações do teste:")
    print(f"   • Polling: a cada {TIMING['polling_interval']}s")
    print(f"   • Mensagens: entre {TIMING['message_interval'][0]}-{TIMING['message_interval'][1]}s")
    print(f"   • Acesso ao index: a cada {TIMING['index_interval']}s")
    print(f"   • Pool de nomes: {len(USER_NAMES)} nomes disponíveis")
    print(f"   • Pool de mensagens: {len(MESSAGE_TEMPLATES)} templates")
    print("="*60 + "\n")

@events.test_stop.add_listener
def on_test_stop(environment, **kwargs):
    """Executado no final do teste."""
    print("\n" + "="*60)
    print("🏁 TESTE DE CARGA FINALIZADO")
    print("="*60)
    print("📈 Verifique os resultados no relatório do Locust!")
    print("💡 Dicas para análise:")
    print("   • Observe a latência média das requisições")
    print("   • Verifique a taxa de erro")
    print("   • Analise o throughput (RPS)")
    print("   • Compare performance entre diferentes cargas")
    print("="*60 + "\n")


# ==========================================
# CONFIGURAÇÕES DE EXECUÇÃO
# ==========================================

# Para usar a versão avançada, descomente a linha abaixo:
# ChatUser = ChatUserAdvanced

if __name__ == "__main__":
    print("🔧 Para executar o teste, use um dos comandos:")
    print("   Interface Web: locust -f load_test.py --host=http://localhost:8000")
    print("   Headless: locust -f load_test.py --host=http://localhost:8000 --users=10 --spawn-rate=2 --run-time=60s --headless")
