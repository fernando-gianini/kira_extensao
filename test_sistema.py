#!/usr/bin/env python3
"""
Script para testar o sistema completo
"""

import subprocess
import time
import sys
import os

def start_servers():
    """Inicia os servidores necessários"""
    print("🚀 Iniciando servidores...")
    
    # Servidor WebSocket
    ws_process = subprocess.Popen([
        sys.executable, 'kira_server.py'
    ], cwd=os.getcwd())
    
    time.sleep(2)
    
    # Servidor HTTP
    http_process = subprocess.Popen([
        sys.executable, 'kira_http_server.py'
    ], cwd=os.getcwd())
    
    time.sleep(2)
    
    print("✅ Servidores iniciados!")
    print("📡 WebSocket: ws://127.0.0.1:8765")
    print("🌐 HTTP: http://127.0.0.1:8767")
    print("\n📋 PASSOS PARA TESTE:")
    print("1. Abra Chrome e vá para chrome://extensions/")
    print("2. Ative 'Modo do desenvolvedor'")
    print("3. Clique 'Carregar sem compactação'")
    print("4. Selecione a pasta 'extension'")
    print("5. Abra qualquer site e clique no botão K")
    print("6. Clique 'Entrar com Google' (modo mock)")
    print("7. Teste o chat e relatórios")
    print("\n⚠️  Pressione Ctrl+C para parar os servidores")
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n🛑 Parando servidores...")
        ws_process.terminate()
        http_process.terminate()
        print("✅ Servidores parados!")

if __name__ == "__main__":
    start_servers()