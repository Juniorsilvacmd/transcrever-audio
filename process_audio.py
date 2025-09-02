import requests
import base64
import json
from config import UAZAPI_BASE_URL, UAZAPI_TOKEN, TRANSCRIPTION_URL
from chat_integration import ChatIntegration, ContextBuilder

# ------------------- FUNÇÃO PRINCIPAL ------------------- #
def process_whatsapp_audio(webhook_json):
    try:
        message = webhook_json["message"]
        chatid = message["chatid"]
        message_id = message["messageid"]
        
        # Usar o token do webhook se disponível
        token = webhook_json.get("token", UAZAPI_TOKEN)
        headers = {
            "token": token,  # Uazapi usa 'token' em vez de 'Authorization'
            "Content-Type": "application/json"
        }

        # 1. Usar endpoint da Uazapi para baixar áudio descriptografado
        print("Baixando áudio descriptografado via Uazapi...")
        download_payload = {
            "id": message_id,
            "transcribe": False,  # Não transcrever via Uazapi
            "generate_mp3": False,  # Manter formato original (OGG)
            "return_base64": True,  # Retornar base64
            "return_link": False  # Não precisamos do link
        }
        
        download_resp = requests.post(f"{UAZAPI_BASE_URL}/message/download", headers=headers, json=download_payload)
        if download_resp.status_code != 200:
            return {"error": f"Erro ao baixar áudio via Uazapi: {download_resp.text}"}
        
        download_data = download_resp.json()
        audio_base64 = download_data.get("base64Data", "")
        
        if not audio_base64:
            return {"error": "Não foi possível obter áudio em base64"}
        
        print(f"Áudio baixado: {len(audio_base64)} caracteres em base64")

        # 2. Enviar para o serviço adfastltda/audio-to-text para transcrição
        print("Enviando para transcrição...")
        transcription_payload = {"audio_base64": audio_base64, "format": "ogg"}
        res = requests.post(TRANSCRIPTION_URL, json=transcription_payload)
        if res.status_code != 200:
            return {"error": f"Erro na transcrição: {res.text}"}

        transcription = res.json().get("transcript", "")  # Campo correto é "transcript"
        print(f"Transcrição obtida: {len(transcription)} caracteres")
        print(f"Texto transcrito: '{transcription}'")

        # 3. Enviar para sistema de chat e obter resposta inteligente
        chat_integration = ChatIntegration()
        context = ContextBuilder.build_context(webhook_json)
        ai_response = chat_integration.send_to_chat_system(transcription, context)
        print(f"Resposta da IA: '{ai_response}'")

        # 4. Enviar mensagem de volta para o WhatsApp via Uazapi
        send_payload = {
            "number": chatid.split("@")[0],
            "text": ai_response,  # Enviar resposta da IA em vez da transcrição
            "readchat": True
        }
        
        # Headers para envio de mensagem (usa token)
        send_headers = {
            "token": token,
            "Content-Type": "application/json"
        }
        
        print(f"Enviando mensagem: '{ai_response}' para {chatid.split('@')[0]}")
        send_res = requests.post(f"{UAZAPI_BASE_URL}/send/text", headers=send_headers, json=send_payload, timeout=10)
        if send_res.status_code != 200:
            return {"error": f"Erro ao enviar mensagem: {send_res.text}"}
        
        print("Mensagem enviada com sucesso!")

        return {"success": True, "transcription": transcription, "ai_response": ai_response}

    except Exception as e:
        return {"error": str(e)}

# ------------------- TESTE ------------------- #
if __name__ == "__main__":
    # Exemplo: webhook recebido da Uazapi
    with open("webhook.json", "r") as f:
        webhook_data = json.load(f)

    result = process_whatsapp_audio(webhook_data)
    print(result)
