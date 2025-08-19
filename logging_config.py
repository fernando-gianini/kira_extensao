#!/usr/bin/env python3
"""
Configuração padronizada de logging para Kira
"""

import logging
import logging.handlers
import os
from datetime import datetime

def setup_logging(level=None):
    """Configura logging com RotatingFileHandler"""
    
    # Criar diretório de logs
    logs_dir = 'logs'
    os.makedirs(logs_dir, exist_ok=True)
    
    # Nível configurável por env
    log_level = level or os.getenv('KIRA_LOG_LEVEL', 'INFO').upper()
    
    # Configurar formato
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Handler para arquivo com rotação
    file_handler = logging.handlers.RotatingFileHandler(
        filename=os.path.join(logs_dir, 'kira.log'),
        maxBytes=5 * 1024 * 1024,  # 5MB
        backupCount=5,
        encoding='utf-8'
    )
    file_handler.setFormatter(formatter)
    
    # Handler para console
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    
    # Configurar logger raiz
    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, log_level))
    
    # Limpar handlers existentes
    root_logger.handlers.clear()
    
    # Adicionar handlers
    root_logger.addHandler(file_handler)
    root_logger.addHandler(console_handler)
    
    # Log inicial
    logging.info(f"Logging configurado - Nível: {log_level}")
    logging.info(f"Arquivo de log: {os.path.join(logs_dir, 'kira.log')}")
    
    return root_logger

def get_session_logger(pilot_id=None, flight_id=None, session_id=None):
    """Retorna logger com contexto de sessão"""
    logger = logging.getLogger('kira.session')
    
    # Criar adaptador com contexto
    class ContextAdapter(logging.LoggerAdapter):
        def process(self, msg, kwargs):
            context_parts = []
            if self.extra.get('pilot_id'):
                context_parts.append(f"pilot:{self.extra['pilot_id'][:8]}")
            if self.extra.get('flight_id'):
                context_parts.append(f"flight:{self.extra['flight_id'][:8]}")
            if self.extra.get('session_id'):
                context_parts.append(f"session:{self.extra['session_id'][:8]}")
            
            if context_parts:
                return f"[{' '.join(context_parts)}] {msg}", kwargs
            return msg, kwargs
    
    return ContextAdapter(logger, {
        'pilot_id': pilot_id,
        'flight_id': flight_id,
        'session_id': session_id
    })