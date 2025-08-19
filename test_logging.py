#!/usr/bin/env python3
"""
Teste do sistema de logging
"""

import logging
from logging_config import setup_logging, get_session_logger
import time

def test_logging():
    """Testa o sistema de logging"""
    
    # Configurar logging
    setup_logging()
    
    # Logger básico
    logger = logging.getLogger(__name__)
    logger.info("Teste de logging básico")
    logger.warning("Teste de warning")
    logger.error("Teste de erro")
    
    # Logger com contexto
    session_logger = get_session_logger(
        pilot_id="mock_user_123",
        flight_id="flight_001",
        session_id="sess_001"
    )
    
    session_logger.info("Teste com contexto completo")
    session_logger.warning("Warning com contexto")
    
    # Simular erro com stack trace
    try:
        raise ValueError("Erro simulado para teste")
    except Exception as e:
        session_logger.error(f"Erro capturado: {e}", exc_info=True)
    
    # Gerar logs para testar rotação
    for i in range(10):
        logger.info(f"Log de teste {i} - " + "x" * 100)
        time.sleep(0.1)
    
    print("✅ Teste de logging concluído!")
    print("📁 Verifique o arquivo logs/kira.log")

if __name__ == "__main__":
    test_logging()