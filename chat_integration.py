"""
Módulo para integrar com o sistema de chat existente
"""

import requests
import json
import logging
from typing import Dict, Optional
from config import CHAT_SYSTEM_URL, CHAT_SYSTEM_TOKEN

logger = logging.getLogger(__name__)

class ChatIntegration:
    """Integração com o sistema de chat existente"""
    
    def __init__(self):
        self.chat_url = CHAT_SYSTEM_URL
        self.token = CHAT_SYSTEM_TOKEN
    
    def send_to_chat_system(self, transcription: str, context: Dict = None) -> str:
        """
        Envia a transcrição para o sistema de chat e retorna a resposta
        
        Args:
            transcription: Texto transcrito do áudio
            context: Contexto da conversa (número, nome, etc.)
            
        Returns:
            Resposta do sistema de chat
        """
        try:
            # Preparar payload para o sistema de chat
            payload = {
                "message": transcription,
                "context": context or {},
                "source": "whatsapp_audio"
            }
            
            # Headers
            headers = {
                "Content-Type": "application/json"
            }
            
            if self.token:
                headers["Authorization"] = f"Bearer {self.token}"
            
            logger.info(f"Enviando para sistema de chat: {transcription}")
            
            # Fazer requisição para o sistema de chat
            response = requests.post(
                f"{self.chat_url}/chat/process",
                headers=headers,
                json=payload,
                timeout=30
            )
            
            if response.status_code != 200:
                logger.error(f"Erro no sistema de chat: {response.text}")
                return self._get_fallback_response(transcription)
            
            # Processar resposta
            chat_response = response.json()
            ai_response = chat_response.get("response", "")
            
            if not ai_response:
                return self._get_fallback_response(transcription)
            
            logger.info(f"Resposta do chat: {ai_response}")
            return ai_response
            
        except Exception as e:
            logger.error(f"Erro na integração com chat: {str(e)}")
            return self._get_fallback_response(transcription)
    
    def _get_fallback_response(self, transcription: str) -> str:
        """Resposta de fallback quando o sistema de chat não está disponível"""
        
        transcription_lower = transcription.lower()
        
        # Respostas baseadas em palavras-chave
        if any(word in transcription_lower for word in ["olá", "oi", "bom dia", "boa tarde", "boa noite"]):
            return "Olá! Recebi sua mensagem de áudio. Como posso ajudá-lo?"
        
        elif any(word in transcription_lower for word in ["obrigado", "valeu", "agradeço"]):
            return "De nada! Estou aqui para ajudar sempre que precisar."
        
        elif any(word in transcription_lower for word in ["ajuda", "ajudar", "preciso"]):
            return "Claro! Estou aqui para ajudar. O que você precisa?"
        
        elif "?" in transcription:
            return "Boa pergunta! Deixe-me verificar isso para você."
        
        else:
            return "Entendi sua mensagem de áudio. Como posso ajudá-lo?"

class ContextBuilder:
    """Constrói contexto para o sistema de chat"""
    
    @staticmethod
    def build_context(webhook_data: Dict) -> Dict:
        """
        Constrói contexto a partir dos dados do webhook
        
        Args:
            webhook_data: Dados recebidos do webhook da Uazapi
            
        Returns:
            Contexto formatado para o sistema de chat
        """
        message = webhook_data.get("message", {})
        
        context = {
            "sender_number": message.get("chatid", "").split("@")[0],
            "sender_name": message.get("senderName", "Cliente"),
            "is_group": message.get("isGroup", False),
            "group_name": message.get("groupName", ""),
            "message_id": message.get("messageid", ""),
            "timestamp": message.get("messageTimestamp", ""),
            "platform": "whatsapp",
            "message_type": "audio"
        }
        
        return context
