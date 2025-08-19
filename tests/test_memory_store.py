#!/usr/bin/env python3
"""
Testes para armazenamento de memória por piloto
"""

import pytest
import os
import json
import tempfile
import shutil
import sys
from unittest.mock import patch

# Adicionar path do projeto
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from pilot_auth import PilotAuth

class TestMemoryStore:
    
    def setup_method(self):
        """Setup para cada teste - usar diretório temporário"""
        self.temp_dir = tempfile.mkdtemp()
        self.pilot_auth = PilotAuth()
        self.pilot_auth.pilots_dir = self.temp_dir
        self.test_pilot_id = "test_pilot_123"
    
    def teardown_method(self):
        """Cleanup após cada teste"""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_create_new_pilot(self):
        """Testa criação de novo piloto"""
        pilot_data = self.pilot_auth.create_pilot(self.test_pilot_id)
        
        assert pilot_data['google_id'] == self.test_pilot_id
        assert 'created_at' in pilot_data
        assert 'profile' in pilot_data
        assert 'history' in pilot_data
        assert 'flights' in pilot_data
        assert pilot_data['history'] == []
        assert pilot_data['flights'] == []
    
    def test_save_and_load_pilot(self):
        """Testa salvar e carregar dados do piloto"""
        # Criar dados de teste
        test_data = {
            'google_id': self.test_pilot_id,
            'email': 'test@example.com',
            'name': 'Test Pilot',
            'profile': {
                'voice': {'rate': 1.2, 'pitch': 1.1, 'lang': 'pt-BR'},
                'ocr_profile': 'mission_planner'
            },
            'history': [
                {'timestamp': '2024-01-01T10:00:00', 'role': 'user', 'text': 'test message'}
            ],
            'flights': []
        }
        
        # Salvar
        self.pilot_auth.save_pilot(self.test_pilot_id, test_data)
        
        # Verificar se arquivo foi criado
        file_path = self.pilot_auth.get_pilot_file_path(self.test_pilot_id)
        assert os.path.exists(file_path)
        
        # Carregar e verificar
        loaded_data = self.pilot_auth.load_pilot(self.test_pilot_id)
        assert loaded_data['google_id'] == self.test_pilot_id
        assert loaded_data['email'] == 'test@example.com'
        assert loaded_data['profile']['voice']['rate'] == 1.2
        assert len(loaded_data['history']) == 1
    
    def test_append_history(self):
        """Testa adição ao histórico"""
        # Criar piloto
        self.pilot_auth.create_pilot(self.test_pilot_id)
        
        # Adicionar ao histórico
        self.pilot_auth.append_history(self.test_pilot_id, 'user', 'Hello Kira')
        self.pilot_auth.append_history(self.test_pilot_id, 'assistant', 'Hello pilot!')
        
        # Verificar
        pilot_data = self.pilot_auth.load_pilot(self.test_pilot_id)
        assert len(pilot_data['history']) == 2
        assert pilot_data['history'][0]['role'] == 'user'
        assert pilot_data['history'][0]['text'] == 'Hello Kira'
        assert pilot_data['history'][1]['role'] == 'assistant'
        assert pilot_data['history'][1]['text'] == 'Hello pilot!'
    
    def test_history_limit(self):
        """Testa limite do histórico (100 entradas)"""
        # Criar piloto
        self.pilot_auth.create_pilot(self.test_pilot_id)
        
        # Adicionar 150 entradas
        for i in range(150):
            self.pilot_auth.append_history(self.test_pilot_id, 'user', f'Message {i}')
        
        # Verificar que mantém apenas 100
        pilot_data = self.pilot_auth.load_pilot(self.test_pilot_id)
        assert len(pilot_data['history']) == 100
        assert pilot_data['history'][0]['text'] == 'Message 50'  # Primeiras 50 removidas
        assert pilot_data['history'][-1]['text'] == 'Message 149'
    
    def test_update_profile(self):
        """Testa atualização de perfil"""
        # Criar piloto
        self.pilot_auth.create_pilot(self.test_pilot_id)
        
        # Atualizar perfil
        new_profile = {
            'voice': {'rate': 1.5, 'pitch': 0.8, 'lang': 'en-US'},
            'ocr_profile': 'custom_profile'
        }
        self.pilot_auth.update_profile(self.test_pilot_id, new_profile)
        
        # Verificar
        pilot_data = self.pilot_auth.load_pilot(self.test_pilot_id)
        assert pilot_data['profile']['voice']['rate'] == 1.5
        assert pilot_data['profile']['voice']['lang'] == 'en-US'
        assert pilot_data['profile']['ocr_profile'] == 'custom_profile'
    
    def test_concurrent_access_simulation(self):
        """Simula acesso concorrente (sem locks reais, apenas teste básico)"""
        # Criar piloto
        self.pilot_auth.create_pilot(self.test_pilot_id)
        
        # Simular múltiplas operações
        for i in range(10):
            self.pilot_auth.append_history(self.test_pilot_id, 'user', f'Concurrent message {i}')
            
        # Verificar integridade
        pilot_data = self.pilot_auth.load_pilot(self.test_pilot_id)
        assert len(pilot_data['history']) == 10
        
        # Verificar ordem
        for i in range(10):
            assert pilot_data['history'][i]['text'] == f'Concurrent message {i}'
    
    def test_file_corruption_handling(self):
        """Testa tratamento de arquivo corrompido"""
        # Criar arquivo corrompido
        file_path = self.pilot_auth.get_pilot_file_path(self.test_pilot_id)
        with open(file_path, 'w') as f:
            f.write("invalid json content")
        
        # Deve criar novo piloto em caso de erro
        pilot_data = self.pilot_auth.load_pilot(self.test_pilot_id)
        assert pilot_data['google_id'] == self.test_pilot_id
        assert pilot_data['history'] == []

if __name__ == "__main__":
    pytest.main([__file__])