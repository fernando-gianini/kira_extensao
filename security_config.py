#!/usr/bin/env python3
"""
Configuração de segurança para Kira
"""

import os
import logging
from typing import List, Optional
from urllib.parse import urlparse

logger = logging.getLogger(__name__)

class SecurityConfig:
    def __init__(self):
        self.app_token = os.getenv('APP_TOKEN', 'kira_dev_token_123456789')
        self.allowed_extension_ids = os.getenv('ALLOWED_EXTENSION_IDS', '').split(',')
        self.dev_mode = os.getenv('DEV_MODE', 'true').lower() == 'true'
        
        logger.info(f"Segurança configurada - Dev mode: {self.dev_mode}")
        
    def validate_token(self, token: str) -> bool:
        """Valida token de aplicação"""
        if not token:
            return False
        return token == self.app_token
    
    def validate_origin(self, origin: str) -> bool:
        """Valida origem da requisição"""
        if not origin:
            return False
            
        parsed = urlparse(origin)
        
        # Permitir localhost em modo dev
        if self.dev_mode and parsed.hostname in ['localhost', '127.0.0.1']:
            return True
            
        # Permitir extensões Chrome
        if parsed.scheme == 'chrome-extension':
            ext_id = parsed.hostname
            return ext_id in self.allowed_extension_ids
            
        return False
    
    def get_cors_headers(self, origin: str = None) -> dict:
        """Retorna headers CORS apropriados"""
        headers = {
            'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
            'Access-Control-Allow-Headers': 'Content-Type, Authorization'
        }
        
        if origin and self.validate_origin(origin):
            headers['Access-Control-Allow-Origin'] = origin
        elif self.dev_mode:
            headers['Access-Control-Allow-Origin'] = '*'
            
        return headers

# Instância global
security = SecurityConfig()