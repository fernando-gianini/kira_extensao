#!/usr/bin/env python3
"""
Kira WebSocket Server - Bridge entre extensão Chrome e backend Python
"""

import asyncio
import json
import logging
import os
import uuid
from datetime import datetime
from typing import Dict, Set
import websockets
import sys
from urllib.parse import parse_qs, urlparse
from dotenv import load_dotenv
from logging_config import setup_logging, get_session_logger
from security_config import security

sys.path.append('kira_web')
try:
    from core.kira_core import KiraCore
except ImportError:
    KiraCore = None

# Carregar configurações do .env
load_dotenv()

# Configuração
WS_HOST = os.getenv('KIRA_WS_HOST', '127.0.0.1')
WS_PORT = int(os.getenv('WS_PORT', '8765'))

# Setup logging padronizado
setup_logging()
logger = logging.getLogger(__name__)

class KiraWebSocketServer:
    def __init__(self):
        # Usar sempre modo simulado por enquanto
        logger.info("Usando modo simulado - KiraCore desabilitado")
        self.kira_core = None
        self.connected_clients: Dict = {}  # websocket -> session_info
        self.telemetry_subscribers: Set = set()
        
    async def register_client(self, websocket):
        """Registra novo cliente conectado"""
        session_id = str(uuid.uuid4())[:8]
        session_info = {
            'session_id': session_id,
            'connected_at': datetime.now(),
            'pilot_id': None
        }
        
        self.connected_clients[websocket] = session_info
        
        session_logger = get_session_logger(session_id=session_id)
        session_logger.info(f"Cliente conectado. Total: {len(self.connected_clients)}")
        
    async def unregister_client(self, websocket):
        """Remove cliente desconectado"""
        session_info = self.connected_clients.pop(websocket, {})
        self.telemetry_subscribers.discard(websocket)
        
        session_logger = get_session_logger(session_id=session_info.get('session_id'))
        session_logger.info(f"Cliente desconectado. Total: {len(self.connected_clients)}")
        
    async def handle_message(self, websocket, message: str):
        """Processa mensagem recebida do cliente"""
        session_info = self.connected_clients.get(websocket, {})
        session_id = session_info.get('session_id')
        
        try:
            data = json.loads(message)
            msg_type = data.get('type')
            pilot_id = data.get('pilot_id', 'default')
            payload = data.get('payload', {})
            auth_token = data.get('auth_token')
            
            # Validar token se fornecido
            user_info = None
            if auth_token:
                from pilot_auth import pilot_auth
                user_info = pilot_auth.validate_google_token(auth_token)
                if user_info:
                    pilot_id = user_info['sub']
                    session_info['pilot_id'] = pilot_id
            
            session_logger = get_session_logger(pilot_id=pilot_id, session_id=session_id)
            session_logger.info(f"Mensagem recebida: {msg_type}")
            
            if msg_type == 'chat':
                await self.handle_chat(websocket, pilot_id, payload, user_info, session_logger)
            elif msg_type == 'pilot_stats_subscribe':
                await self.handle_pilot_stats_subscribe(websocket, pilot_id, session_logger)
            elif msg_type == 'telemetry_subscribe':
                await self.handle_pilot_stats_subscribe(websocket, pilot_id, session_logger)
            else:
                session_logger.warning(f"Tipo de mensagem desconhecido: {msg_type}")
                await self.send_error(websocket, f"Tipo de mensagem desconhecido: {msg_type}")
                
        except json.JSONDecodeError as e:
            session_logger.error(f"JSON inválido: {e}")
            await self.send_error(websocket, "Formato JSON inválido")
        except Exception as e:
            session_logger.error(f"Erro ao processar mensagem: {e}", exc_info=True)
            await self.send_error(websocket, str(e))
            
    async def handle_chat(self, websocket, pilot_id: str, payload: Dict, user_info: Dict = None, session_logger=None):
        """Processa mensagem de chat"""
        user_text = payload.get('text', '')
        if not user_text:
            return
            
        if not session_logger:
            session_logger = get_session_logger(pilot_id=pilot_id)
            
        session_logger.info(f"Chat: '{user_text[:50]}...'")
            
        try:
            if self.kira_core:
                # Usar kira_core real
                response = self.kira_core.send_text_command(user_text)
                session_logger.info("Resposta gerada via KiraCore")
            else:
                # Resposta mock mais natural
                responses = {
                    'altitude': 'Altitude atual: 150 metros',
                    'bateria': 'Bateria em 78%, nível adequado para continuar o voo',
                    'velocidade': 'Velocidade atual: 22 km/h',
                    'gps': 'GPS conectado com 12 satélites, sinal forte',
                    'status': 'Todos os sistemas operacionais, voo seguro para continuar',
                    'pouso': 'Condições favoráveis para pouso, vento calmo'
                }
                
                user_lower = user_text.lower()
                for key, resp in responses.items():
                    if key in user_lower:
                        response = resp
                        break
                else:
                    name = user_info.get('name', 'piloto') if user_info else 'piloto'
                    response = f"Olá {name}! Entendi sua pergunta sobre '{user_text}'. Como copiloto, recomendo verificar os instrumentos de voo."
                
                session_logger.info("Resposta gerada via mock")
            
            # Salvar no histórico se autenticado
            if user_info:
                from pilot_auth import pilot_auth
                pilot_auth.append_history(pilot_id, 'user', user_text)
                pilot_auth.append_history(pilot_id, 'assistant', response)
                session_logger.info("Histórico salvo")
            
            # Enviar resposta de volta apenas uma vez
            await self.send_message(websocket, {
                'type': 'chat',
                'pilot_id': pilot_id,
                'payload': {'text': response}
            })
            
        except Exception as e:
            session_logger.error(f"Erro no chat: {e}", exc_info=True)
            await self.send_error(websocket, "Erro ao processar comando")
            
    async def handle_pilot_stats_subscribe(self, websocket, pilot_id: str, session_logger=None):
        """Inscreve cliente para receber estatísticas do piloto"""
        self.telemetry_subscribers.add(websocket)
        
        if not session_logger:
            session_logger = get_session_logger(pilot_id=pilot_id)
            
        session_logger.info(f"Inscrito para estatísticas. Total: {len(self.telemetry_subscribers)}")
        
        # Confirmar inscrição
        await self.send_message(websocket, {
            'type': 'pilot_stats_subscribe',
            'pilot_id': pilot_id,
            'payload': {'status': 'subscribed'}
        })
        
    async def send_message(self, websocket, message: Dict):
        """Envia mensagem para cliente específico"""
        try:
            await websocket.send(json.dumps(message))
        except websockets.exceptions.ConnectionClosed:
            await self.unregister_client(websocket)
            
    async def send_error(self, websocket, error_msg: str):
        """Envia mensagem de erro"""
        await self.send_message(websocket, {
            'type': 'error',
            'payload': {'error': error_msg}
        })
        
    async def broadcast_pilot_stats(self):
        """Envia estatísticas do piloto para todos os inscritos"""
        if not self.telemetry_subscribers:
            return
            
        # Obter estatísticas do piloto (sempre usar mock por enquanto)
        stats_data = self._get_mock_pilot_stats()
        
        message = {
            'type': 'pilot_stats',
            'payload': {'stats': stats_data}
        }
        
        # Enviar para todos os inscritos
        disconnected = set()
        for websocket in self.telemetry_subscribers:
            try:
                await websocket.send(json.dumps(message))
            except websockets.exceptions.ConnectionClosed:
                disconnected.add(websocket)
            except Exception as e:
                logger.error(f"Erro ao enviar estatísticas: {e}")
                disconnected.add(websocket)
                
        # Remover clientes desconectados
        for websocket in disconnected:
            await self.unregister_client(websocket)
    
    def _get_mock_pilot_stats(self):
        """Retorna estatísticas simuladas do piloto"""
        return {
            'total_flights': 127,
            'total_hours': 45.8,
            'monthly_flights': 8,
            'monthly_hours': 12.3,
            'timestamp': datetime.now().isoformat()
        }
            
    async def stats_loop(self):
        """Loop de envio de estatísticas a cada 5 segundos"""
        while True:
            await asyncio.sleep(5)
            await self.broadcast_pilot_stats()
            
    async def handle_client(self, websocket, path):
        """Handler principal para conexões WebSocket"""
        # Validar token de autenticação
        query_params = parse_qs(urlparse(path).query)
        token = query_params.get('token', [None])[0]
        
        if not security.validate_token(token):
            logger.warning(f"Conexão rejeitada - token inválido: {websocket.remote_address}")
            await websocket.close(code=4001, reason="Token inválido")
            return
            
        # Validar origem
        origin = websocket.request_headers.get('Origin')
        if not security.validate_origin(origin):
            logger.warning(f"Conexão rejeitada - origem inválida: {origin}")
            await websocket.close(code=4002, reason="Origem não permitida")
            return
        
        await self.register_client(websocket)
        logger.info(f"Conexão autorizada de {origin}")
        
        try:
            async for message in websocket:
                await self.handle_message(websocket, message)
        except websockets.exceptions.ConnectionClosed:
            pass
        finally:
            await self.unregister_client(websocket)

async def main():
    """Inicia o servidor WebSocket"""
    server = KiraWebSocketServer()
    
    # Iniciar loop de estatísticas
    asyncio.create_task(server.stats_loop())
    
    # Iniciar servidor WebSocket
    logger.info(f"Iniciando servidor WebSocket em ws://{WS_HOST}:{WS_PORT}")
    
    async with websockets.serve(server.handle_client, WS_HOST, WS_PORT):
        await asyncio.Future()  # Run forever

if __name__ == "__main__":
    asyncio.run(main())