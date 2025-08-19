#!/usr/bin/env python3
"""
Sistema de autenticação e memória por piloto
"""

import json
import os
import logging
from datetime import datetime
from typing import Dict, Optional
import requests
import jwt
from functools import wraps

logger = logging.getLogger(__name__)

class PilotAuth:
    def __init__(self):
        self.pilots_dir = 'pilots'
        os.makedirs(self.pilots_dir, exist_ok=True)
        
    def validate_google_token(self, token: str) -> Optional[Dict]:
        """Valida token Google e retorna dados do usuário"""
        
        # Modo mock para teste local
        if token == 'mock_token_123':
            return {
                'sub': 'mock_user_123',
                'email': 'teste@gmail.com',
                'name': 'Usuário Teste',
                'picture': 'https://via.placeholder.com/40'
            }
        
        # Código real OAuth2 (descomentado quando configurado)
        """
        try:
            # Verificar token com Google
            response = requests.get(
                f'https://www.googleapis.com/oauth2/v1/tokeninfo?access_token={token}',
                timeout=5
            )
            
            if response.status_code == 200:
                token_info = response.json()
                
                # Obter informações do usuário
                user_response = requests.get(
                    'https://www.googleapis.com/oauth2/v2/userinfo',
                    headers={'Authorization': f'Bearer {token}'},
                    timeout=5
                )
                
                if user_response.status_code == 200:
                    user_info = user_response.json()
                    return {
                        'sub': user_info.get('id'),
                        'email': user_info.get('email'),
                        'name': user_info.get('name'),
                        'picture': user_info.get('picture')
                    }
                    
        except Exception as e:
            logger.error(f"Erro na validação do token: {e}")
        """
            
        return None
    
    def get_pilot_file_path(self, google_id: str) -> str:
        """Retorna caminho do arquivo do piloto"""
        return os.path.join(self.pilots_dir, f'pilot_{google_id}.json')
    
    def load_pilot(self, google_id: str) -> Dict:
        """Carrega dados do piloto"""
        file_path = self.get_pilot_file_path(google_id)
        
        if os.path.exists(file_path):
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                logger.error(f"Erro ao carregar piloto {google_id}: {e}")
        
        # Criar piloto novo
        return self.create_pilot(google_id)
    
    def create_pilot(self, google_id: str) -> Dict:
        """Cria novo piloto"""
        pilot_data = {
            'google_id': google_id,
            'email': '',
            'name': '',
            'created_at': datetime.now().isoformat(),
            'profile': {
                'voice': {'rate': 1.0, 'pitch': 1.0, 'lang': 'pt-BR'},
                'ocr_profile': 'default'
            },
            'history': [],
            'flights': []
        }
        
        self.save_pilot(google_id, pilot_data)
        logger.info(f"Novo piloto criado: {google_id}")
        return pilot_data
    
    def save_pilot(self, google_id: str, data: Dict):
        """Salva dados do piloto"""
        file_path = self.get_pilot_file_path(google_id)
        
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            logger.error(f"Erro ao salvar piloto {google_id}: {e}")
    
    def append_history(self, google_id: str, role: str, text: str):
        """Adiciona interação ao histórico"""
        pilot_data = self.load_pilot(google_id)
        
        pilot_data['history'].append({
            'timestamp': datetime.now().isoformat(),
            'role': role,
            'text': text
        })
        
        # Manter apenas últimas 100 interações
        if len(pilot_data['history']) > 100:
            pilot_data['history'] = pilot_data['history'][-100:]
        
        self.save_pilot(google_id, pilot_data)
    
    def update_profile(self, google_id: str, profile_data: Dict):
        """Atualiza perfil do piloto"""
        pilot_data = self.load_pilot(google_id)
        pilot_data['profile'].update(profile_data)
        self.save_pilot(google_id, pilot_data)

# Instância global
pilot_auth = PilotAuth()