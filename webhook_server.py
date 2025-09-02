from flask import Flask, request, jsonify
import json
import requests
import base64
import logging
from datetime import datetime
from config import (
    UAZAPI_BASE_URL, TRANSCRIPTION_URL, WEBHOOK_HOST, WEBHOOK_PORT, 
    WEBHOOK_DEBUG, LOG_LEVEL, LOG_FORMAT
)
from chat_integration import ChatIntegration, ContextBuilder

# Configurar logging
logging.basicConfig(level=getattr(logging, LOG_LEVEL), format=LOG_FORMAT)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Inicializar integração com chat
chat_integration = ChatIntegration()

def process_whatsapp_audio(webhook_data):
    """
    Processa áudio do WhatsApp recebido via webhook
    """
    try:
        message = webhook_data["message"]
        chatid = message["chatid"]
        message_id = message["messageid"]
        token = webhook_data.get("token")
        
        logger.info(f"Processando áudio - Message ID: {message_id}, Chat: {chatid}")
        
        # Headers para Uazapi
        headers = {
            "token": token,
            "Content-Type": "application/json"
        }

        # 1️⃣ Baixar áudio descriptografado via Uazapi
        logger.info("Baixando áudio via Uazapi...")
        download_payload = {
            "id": message_id,
            "transcribe": False,
            "generate_mp3": False,
            "return_base64": True,
            "return_link": False
        }
        
        download_resp = requests.post(f"{UAZAPI_BASE_URL}/message/download", headers=headers, json=download_payload)
        if download_resp.status_code != 200:
            logger.error(f"Erro ao baixar áudio: {download_resp.text}")
            return {"error": f"Erro ao baixar áudio: {download_resp.text}"}
        
        download_data = download_resp.json()
        audio_base64 = download_data.get("base64Data", "")
        
        if not audio_base64:
            logger.error("Não foi possível obter áudio em base64")
            return {"error": "Não foi possível obter áudio em base64"}
        
        logger.info(f"Áudio baixado: {len(audio_base64)} caracteres em base64")

        # 2️⃣ Enviar para transcrição
        logger.info("Enviando para transcrição...")
        transcription_payload = {"audio_base64": audio_base64, "format": "ogg"}
        res = requests.post(TRANSCRIPTION_URL, json=transcription_payload)
        if res.status_code != 200:
            logger.error(f"Erro na transcrição: {res.text}")
            return {"error": f"Erro na transcrição: {res.text}"}

        transcription = res.json().get("transcript", "")
        logger.info(f"Transcrição obtida: '{transcription}'")

        # 3. Enviar para sistema de chat e obter resposta inteligente
        context = ContextBuilder.build_context(webhook_data)
        ai_response = chat_integration.send_to_chat_system(transcription, context)
        logger.info(f"Resposta da IA: '{ai_response}'")

        # 4. Enviar mensagem de volta
        send_payload = {
            "number": chatid.split("@")[0],
            "text": ai_response,  # Enviar resposta da IA em vez da transcrição
            "readchat": True
        }
        
        send_headers = {
            "token": token,
            "Content-Type": "application/json"
        }
        
        logger.info(f"Enviando mensagem: '{ai_response}' para {chatid.split('@')[0]}")
        send_res = requests.post(f"{UAZAPI_BASE_URL}/send/text", headers=send_headers, json=send_payload, timeout=10)
        if send_res.status_code != 200:
            logger.error(f"Erro ao enviar mensagem: {send_res.text}")
            return {"error": f"Erro ao enviar mensagem: {send_res.text}"}
        
        logger.info("Mensagem enviada com sucesso!")
        return {"success": True, "transcription": transcription, "ai_response": ai_response}

    except Exception as e:
        logger.error(f"Erro no processamento: {str(e)}")
        return {"error": str(e)}

@app.route('/', methods=['GET'])
def health_check():
    """Endpoint para verificar se o servidor está funcionando"""
    return jsonify({
        "status": "online",
        "service": "WhatsApp Audio Transcription Webhook",
        "timestamp": datetime.now().isoformat()
    })

@app.route('/webhook', methods=['POST'])
def webhook_handler():
    """
    Endpoint principal do webhook que recebe dados da Uazapi
    """
    try:
        # Log da requisição recebida
        logger.info(f"Webhook recebido - IP: {request.remote_addr}")
        logger.info(f"Headers: {dict(request.headers)}")
        
        # Verificar se é JSON
        if not request.is_json:
            logger.error("Requisição não é JSON")
            return jsonify({"error": "Content-Type deve ser application/json"}), 400
        
        # Obter dados do webhook
        webhook_data = request.get_json()
        logger.info(f"Dados recebidos: {json.dumps(webhook_data, indent=2)}")
        
        # Verificar se é uma mensagem de áudio
        if webhook_data.get("EventType") == "messages":
            message = webhook_data.get("message", {})
            message_type = message.get("messageType")
            media_type = message.get("mediaType")
            
            logger.info(f"Tipo de mensagem: {message_type}, Tipo de mídia: {media_type}")
            
            # Processar apenas mensagens de áudio
            if message_type == "AudioMessage" and media_type == "ptt":
                logger.info("Processando mensagem de áudio...")
                result = process_whatsapp_audio(webhook_data)
                
                if result.get("success"):
                    return jsonify({
                        "status": "success",
                        "message": "Áudio processado com sucesso",
                        "transcription": result.get("transcription"),
                        "timestamp": datetime.now().isoformat()
                    })
                else:
                    return jsonify({
                        "status": "error",
                        "message": "Erro no processamento do áudio",
                        "error": result.get("error"),
                        "timestamp": datetime.now().isoformat()
                    }), 500
            else:
                logger.info("Mensagem não é de áudio, ignorando...")
                return jsonify({
                    "status": "ignored",
                    "message": "Mensagem não é de áudio",
                    "timestamp": datetime.now().isoformat()
                })
        else:
            logger.info("Evento não é de mensagem, ignorando...")
            return jsonify({
                "status": "ignored",
                "message": "Evento não é de mensagem",
                "timestamp": datetime.now().isoformat()
            })
            
    except Exception as e:
        logger.error(f"Erro no webhook: {str(e)}")
        return jsonify({
            "status": "error",
            "message": "Erro interno do servidor",
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }), 500

@app.route('/test', methods=['POST'])
def test_endpoint():
    """
    Endpoint para testar o processamento com dados de exemplo
    """
    try:
        # Carregar dados de teste do arquivo webhook.json
        with open("webhook.json", "r") as f:
            test_data = json.load(f)
        
        logger.info("Testando processamento com dados de exemplo...")
        result = process_whatsapp_audio(test_data)
        
        return jsonify({
            "status": "test_completed",
            "result": result,
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Erro no teste: {str(e)}")
        return jsonify({
            "status": "error",
            "message": "Erro no teste",
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }), 500

if __name__ == '__main__':
    print("Iniciando servidor webhook...")
    print("Endpoints disponíveis:")
    print("   GET  / - Health check")
    print("   POST /webhook - Webhook principal")
    print("   POST /test - Teste com dados de exemplo")
    print(f"Servidor rodando em: http://{WEBHOOK_HOST}:{WEBHOOK_PORT}")
    
    app.run(host=WEBHOOK_HOST, port=WEBHOOK_PORT, debug=WEBHOOK_DEBUG)
