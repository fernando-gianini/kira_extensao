# Makefile para Kira MVP

.PHONY: dev test package clean install

# Instalar dependências
install:
	@echo "📦 Instalando dependências..."
	pip install -r requirements.txt

# Desenvolvimento - rodar servidores com hot reload
dev:
	@echo "🚀 Iniciando servidores em modo desenvolvimento..."
	@echo "📡 WebSocket: ws://127.0.0.1:8765?token=kira_dev_token_123456789"
	@echo "🌐 HTTP: http://127.0.0.1:8770"
	@echo "⚠️  Pressione Ctrl+C para parar"
	@start /B python kira_server.py
	@timeout /t 2 /nobreak >nul
	@python kira_http_server.py

# Testes unitários
test:
	@echo "🧪 Executando testes..."
	@echo "📊 Criando dados de exemplo..."
	@python tests\data\sample_frame.py
	pytest tests/ -v --tb=short

# Empacotar extensão
package:
	@echo "📦 Empacotando extensão..."
	@if exist kira_extension.zip del kira_extension.zip
	@powershell Compress-Archive -Path extension\* -DestinationPath kira_extension.zip
	@echo "✅ Extensão empacotada: kira_extension.zip"

# Limpar arquivos temporários
clean:
	@echo "🧹 Limpando arquivos temporários..."
	@if exist __pycache__ rmdir /s /q __pycache__
	@if exist .pytest_cache rmdir /s /q .pytest_cache
	@if exist *.pyc del *.pyc
	@if exist logs\*.log del logs\*.log
	@echo "✅ Limpeza concluída"

# Ajuda
help:
	@echo "Comandos disponíveis:"
	@echo "  make install  - Instalar dependências"
	@echo "  make dev      - Rodar em modo desenvolvimento"
	@echo "  make test     - Executar testes"
	@echo "  make package  - Empacotar extensão"
	@echo "  make clean    - Limpar arquivos temporários"