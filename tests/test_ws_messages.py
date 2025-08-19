#!/usr/bin/env python3
"""
Testes para validação de schemas JSON das mensagens WebSocket
"""

import pytest
import json
from dataclasses import dataclass, asdict
from typing import Dict, Any, Optional

@dataclass
class ChatMessage:
    """Schema para mensagens de chat"""
    type: str
    pilot_id: str
    payload: Dict[str, Any]
    auth_token: Optional[str] = None
    
    def __post_init__(self):
        if self.type not in ['chat', 'pilot_stats_subscribe', 'telemetry_subscribe']:
            raise ValueError(f"Tipo inválido: {self.type}")
        
        if self.type == 'chat' and 'text' not in self.payload:
            raise ValueError("Mensagem de chat deve conter 'text' no payload")

@dataclass
class ChatResponse:
    """Schema para respostas de chat"""
    type: str
    pilot_id: str
    payload: Dict[str, str]
    
    def __post_init__(self):
        if self.type != 'chat':
            raise ValueError(f"Tipo deve ser 'chat', recebido: {self.type}")
        
        if 'text' not in self.payload:
            raise ValueError("Resposta deve conter 'text' no payload")

@dataclass
class PilotStatsMessage:
    """Schema para estatísticas do piloto"""
    type: str
    payload: Dict[str, Any]
    
    def __post_init__(self):
        if self.type != 'pilot_stats':
            raise ValueError(f"Tipo deve ser 'pilot_stats', recebido: {self.type}")
        
        required_stats = ['total_flights', 'total_hours', 'monthly_flights', 'monthly_hours']
        stats = self.payload.get('stats', {})
        
        for stat in required_stats:
            if stat not in stats:
                raise ValueError(f"Estatística obrigatória ausente: {stat}")

class TestWebSocketMessages:
    
    def test_valid_chat_message(self):
        """Testa mensagem de chat válida"""
        message_data = {
            'type': 'chat',
            'pilot_id': 'pilot_123',
            'payload': {'text': 'Hello Kira', 'profile': 'default'},
            'auth_token': 'token_123'
        }
        
        # Deve criar sem erro
        message = ChatMessage(**message_data)
        assert message.type == 'chat'
        assert message.pilot_id == 'pilot_123'
        assert message.payload['text'] == 'Hello Kira'
    
    def test_invalid_chat_message_type(self):
        """Testa mensagem com tipo inválido"""
        message_data = {
            'type': 'invalid_type',
            'pilot_id': 'pilot_123',
            'payload': {'text': 'Hello Kira'}
        }
        
        with pytest.raises(ValueError, match="Tipo inválido"):
            ChatMessage(**message_data)
    
    def test_chat_message_missing_text(self):
        """Testa mensagem de chat sem texto"""
        message_data = {
            'type': 'chat',
            'pilot_id': 'pilot_123',
            'payload': {'profile': 'default'}  # Sem 'text'
        }
        
        with pytest.raises(ValueError, match="deve conter 'text'"):
            ChatMessage(**message_data)
    
    def test_valid_chat_response(self):
        """Testa resposta de chat válida"""
        response_data = {
            'type': 'chat',
            'pilot_id': 'pilot_123',
            'payload': {'text': 'Hello pilot!'}
        }
        
        response = ChatResponse(**response_data)
        assert response.type == 'chat'
        assert response.payload['text'] == 'Hello pilot!'
    
    def test_invalid_chat_response(self):
        """Testa resposta de chat inválida"""
        response_data = {
            'type': 'error',  # Tipo errado
            'pilot_id': 'pilot_123',
            'payload': {'text': 'Hello pilot!'}
        }
        
        with pytest.raises(ValueError, match="Tipo deve ser 'chat'"):
            ChatResponse(**response_data)
    
    def test_valid_pilot_stats_message(self):
        """Testa mensagem de estatísticas válida"""
        stats_data = {
            'type': 'pilot_stats',
            'payload': {
                'stats': {
                    'total_flights': 127,
                    'total_hours': 45.8,
                    'monthly_flights': 8,
                    'monthly_hours': 12.3,
                    'timestamp': '2024-01-01T10:00:00'
                }
            }
        }
        
        message = PilotStatsMessage(**stats_data)
        assert message.type == 'pilot_stats'
        assert message.payload['stats']['total_flights'] == 127
    
    def test_pilot_stats_missing_required_field(self):
        """Testa estatísticas com campo obrigatório ausente"""
        stats_data = {
            'type': 'pilot_stats',
            'payload': {
                'stats': {
                    'total_flights': 127,
                    'total_hours': 45.8,
                    # Faltando monthly_flights e monthly_hours
                }
            }
        }
        
        with pytest.raises(ValueError, match="Estatística obrigatória ausente"):
            PilotStatsMessage(**stats_data)
    
    def test_subscribe_message(self):
        """Testa mensagem de inscrição"""
        message_data = {
            'type': 'pilot_stats_subscribe',
            'pilot_id': 'pilot_123',
            'payload': {}
        }
        
        message = ChatMessage(**message_data)
        assert message.type == 'pilot_stats_subscribe'
    
    def test_telemetry_subscribe_message(self):
        """Testa mensagem de inscrição de telemetria"""
        message_data = {
            'type': 'telemetry_subscribe',
            'pilot_id': 'pilot_123',
            'payload': {}
        }
        
        message = ChatMessage(**message_data)
        assert message.type == 'telemetry_subscribe'
    
    def test_json_serialization(self):
        """Testa serialização JSON"""
        message = ChatMessage(
            type='chat',
            pilot_id='pilot_123',
            payload={'text': 'Hello Kira'},
            auth_token='token_123'
        )
        
        # Converter para JSON e voltar
        json_str = json.dumps(asdict(message))
        parsed = json.loads(json_str)
        
        # Recriar objeto
        recreated = ChatMessage(**parsed)
        assert recreated.type == message.type
        assert recreated.pilot_id == message.pilot_id
        assert recreated.payload == message.payload
    
    def test_message_validation_with_real_data(self):
        """Testa validação com dados reais simulados"""
        # Simular mensagem real do frontend
        frontend_message = {
            "type": "chat",
            "pilot_id": "mock_user_123",
            "payload": {
                "text": "Kira, qual a altitude atual?",
                "profile": "mission_planner"
            },
            "auth_token": "mock_token_123"
        }
        
        # Deve validar sem erro
        message = ChatMessage(**frontend_message)
        assert message.payload['text'] == "Kira, qual a altitude atual?"
        
        # Simular resposta do backend
        backend_response = {
            "type": "chat",
            "pilot_id": "mock_user_123",
            "payload": {
                "text": "Altitude atual: 150 metros"
            }
        }
        
        response = ChatResponse(**backend_response)
        assert response.payload['text'] == "Altitude atual: 150 metros"

if __name__ == "__main__":
    pytest.main([__file__])