# WhatsApp Audio Transcription System

Sistema automático para transcrever áudios do WhatsApp e integrar com sistema de chat existente usando Uazapi e adfastltda/audio-to-text.

## Visão Geral

Este sistema recebe áudios do WhatsApp via webhook da Uazapi, transcreve automaticamente usando o serviço adfastltda/audio-to-text, envia a transcrição para seu sistema de chat com IA, e retorna a resposta inteligente para o WhatsApp.

## Arquitetura

```
WhatsApp -> Uazapi -> Webhook -> Download -> Transcrição -> Sistema de Chat -> Resposta IA -> WhatsApp
```

## Componentes

### 1. Webhook Server (webhook_server.py)
- Servidor Flask que recebe dados da Uazapi
- Processa apenas mensagens de áudio
- Integra com serviço de transcrição
- Integra com sistema de chat existente
- Envia respostas inteligentes de volta para o WhatsApp

### 2. Audio Processor (process_audio.py)
- Script standalone para processar áudios individuais
- Usado para testes e processamento manual

### 3. Chat Integration (chat_integration.py)
- Módulo para integrar com seu sistema de chat existente
- Envia transcrições para o sistema de chat
- Recebe respostas inteligentes da IA
- Fallback para respostas básicas

### 4. Configuração (config.py)
- Arquivo de configuração centralizado
- Variáveis de ambiente
- Configurações de timeout e retry
- Configurações do sistema de chat

## Instalação

### Pré-requisitos
- Python 3.7+
- Conta Uazapi ativa
- Serviço adfastltda/audio-to-text rodando na VPS
- Sistema de chat com IA existente

### Dependências
```bash
pip install -r requirements.txt
```

### Configuração
1. Copie o arquivo `env.example` para `.env` e configure as variáveis
2. Configure o token da Uazapi
3. Configure a URL do serviço de transcrição (sua VPS)
4. Configure a URL do seu sistema de chat
5. Configure o webhook na Uazapi

## Uso

### Servidor Webhook
```bash
python webhook_server.py
```

### Processamento Manual
```bash
python process_audio.py
```

## Endpoints

### Webhook Server
- `GET /` - Health check
- `POST /webhook` - Webhook principal
- `POST /test` - Teste com dados de exemplo

## Configuração do Webhook

### Uazapi
- URL: `https://huge-match-65.webhook.cool/webhook`
- Eventos: `messages`
- Método: `POST`

## Estrutura de Dados

### Webhook Input
```json
{
  "EventType": "messages",
  "message": {
    "messageType": "AudioMessage",
    "mediaType": "ptt",
    "messageid": "ID_DA_MENSAGEM",
    "chatid": "NUMERO@s.whatsapp.net",
    "content": {
      "mediaKey": "CHAVE_DE_MIDIA",
      "fileEncSHA256": "HASH_DO_ARQUIVO"
    }
  },
  "token": "TOKEN_UAZAPI"
}
```

### Webhook Output
```json
{
  "status": "success",
  "message": "Áudio processado com sucesso",
  "transcription": "Texto transcrito",
  "timestamp": "2025-09-02T11:32:44.181239"
}
```

## Logs

O sistema gera logs detalhados de:
- Requisições recebidas
- Processamento de áudios
- Transcrições obtidas
- Mensagens enviadas
- Erros encontrados

## Tratamento de Erros

- Validação de dados de entrada
- Tratamento de erros de rede
- Retry automático para falhas temporárias
- Logs detalhados para debugging

## Monitoramento

- Health check endpoint
- Logs estruturados
- Métricas de processamento
- Alertas de erro

## Desenvolvimento

### Estrutura do Projeto
```
webhook/
├── webhook_server.py      # Servidor principal
├── process_audio.py       # Processador standalone
├── chat_integration.py    # Integração com sistema de chat
├── config.py             # Configurações
├── requirements.txt       # Dependências
├── env.example           # Exemplo de variáveis de ambiente
├── README.md             # Documentação
└── webhook.json          # Dados de teste
```

### Testes
```bash
# Teste local
python -m pytest tests/

# Teste manual
curl -X POST http://localhost:5000/test
```

## Deploy

### Produção
1. Configure variáveis de ambiente
2. Execute o servidor com gunicorn
3. Configure proxy reverso
4. Configure SSL/TLS

### Execução Local
```bash
# Instalar dependências
pip install -r requirements.txt

# Executar servidor
python webhook_server.py
```

## Contribuição

1. Fork o projeto
2. Crie uma branch para sua feature
3. Commit suas mudanças
4. Push para a branch
5. Abra um Pull Request

## Licença

Este projeto está sob a licença MIT. Veja o arquivo LICENSE para mais detalhes.

## Suporte

Para suporte, abra uma issue no GitHub ou entre em contato via email.

## Changelog

### v1.0.0
- Implementação inicial
- Webhook server Flask
- Integração com Uazapi para download de áudios
- Integração com adfastltda/audio-to-text para transcrição
- Integração com sistema de chat existente
- Sistema de logs estruturados
- Tratamento de erros e retry
- Configuração via variáveis de ambiente
- Respostas inteligentes via IA
