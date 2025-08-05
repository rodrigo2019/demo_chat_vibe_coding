Quero criar um **script de teste de carga** usando **Locust** para validar a robustez do nosso web app demo de chat.

**Cenário de teste**:  
Cada usuário virtual deve simular o comportamento realista de um usuário no chat, seguindo estas regras:

1. **Polling do GET**:
   - A cada **0.5 segundos**, o usuário virtual faz uma requisição **GET** para o endpoint de mensagens (`/messages` ou equivalente).
   - Este polling será contínuo durante todo o teste.

2. **Envio de mensagens**:
   - A cada intervalo aleatório entre **3 e 5 segundos**, o usuário virtual envia uma mensagem via **POST** para o endpoint de envio (`/messages` ou equivalente).
   - O corpo do POST deve incluir:
     - Nome do usuário (gerado aleatoriamente no início da simulação).
     - Texto da mensagem (pode ser um texto fixo ou gerado aleatoriamente).

3. **Acesso ao index**:
   - A cada **20 segundos**, o usuário virtual faz uma requisição **GET** para a rota principal (`/`), simulando a abertura da página inicial do chat.

**Requisitos técnicos**:
- Criar o script em **Python** usando a biblioteca **Locust**.
- Cada usuário virtual deve manter o estado do seu nome ao longo do teste.
- Usar `between()` para tempos aleatórios onde necessário.
- Configurar o Locust para permitir ajustar facilmente o número de usuários e a taxa de spawn.
- As rotas devem ser configuráveis no início do script (variáveis).

**Objetivo**:
- Medir como o backend responde com múltiplos usuários simultâneos fazendo polling intenso.
- Observar latência, taxa de erro e throughput.
