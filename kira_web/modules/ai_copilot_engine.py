import json
import requests
import random
import datetime
import logging
import os
from openai import ChatCompletion

# Configuração de logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

class CopilotAIEngine:
    def __init__(self):
        # Inicializa a chave da API do OpenAI
        self.api_key = os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("A chave da API do OpenAI não foi configurada. Verifique a variável de ambiente 'OPENAI_API_KEY'.")
        
        # Configuração do modelo
        self.model = "gpt-4"
        self.fallback_mode = False  # Modo offline (fallback)
        logging.info("CopilotAIEngine inicializado com sucesso.")

    def process_command(self, command):
        """
        Processa um comando de texto usando o modelo GPT-4.
        Retorna a resposta gerada ou uma resposta de fallback se o modo offline estiver ativado.
        """
        if self.fallback_mode:
            return self._fallback_response(command)

        try:
            # Chamada para o OpenAI GPT-4
            response = ChatCompletion.create(
                api_key=self.api_key,
                model=self.model,
                messages=[
                    {"role": "system", "content": "Você é um copiloto de IA para operações remotas."},
                    {"role": "user", "content": command}
                ]
            )
            return response.choices[0].message["content"]
        except Exception as e:
            logging.error(f"Erro ao processar comando com GPT-4: {e}")
            self.fallback_mode = True
            return self._fallback_response(command)

    def _fallback_response(self, command):
        """
        Gera uma resposta de fallback para comandos quando o modo offline está ativado.
        """
        logging.warning("Modo offline ativado. Gerando resposta de fallback.")
        responses = {
            "status": "Estou funcionando normalmente.",
            "ajuda": "Estou aqui para ajudar! Pergunte algo relacionado à operação.",
            "bateria": "A bateria está em 75%.",
        }
        return responses.get(command.lower(), "Desculpe, não entendi o comando.")

    def set_fallback_mode(self, mode):
        """
        Ativa ou desativa o modo offline.
        """
        self.fallback_mode = mode
        logging.info(f"Modo offline {'ativado' if mode else 'desativado'}.")