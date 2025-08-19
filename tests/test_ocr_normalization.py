#!/usr/bin/env python3
"""
Testes para normalização de dados OCR
"""

import pytest
import sys
import os

# Usar mock do OCRProcessor para evitar dependências
from tests.mock_ocr_processor import MockOCRProcessor as OCRProcessor

class TestOCRNormalization:
    
    def setup_method(self):
        """Setup para cada teste"""
        self.ocr = OCRProcessor()
    
    def test_battery_voltage_normalization(self):
        """Testa normalização de voltagem da bateria"""
        test_cases = [
            ("12.4V", 12.4),
            ("12,4V", 12.4),
            ("12.4 V", 12.4),
            ("12V", 12.0),
            ("11.8v", 11.8),
            ("Battery: 12.4V", 12.4)
        ]
        
        for input_str, expected in test_cases:
            result = self.ocr._normalize_battery_voltage(input_str)
            assert result == expected, f"Input: {input_str}, Expected: {expected}, Got: {result}"
    
    def test_altitude_normalization(self):
        """Testa normalização de altitude"""
        test_cases = [
            ("93 m", 93.0),
            ("93m", 93.0),
            ("93.5 m", 93.5),
            ("93,5m", 93.5),
            ("Alt: 150m", 150.0),
            ("180.5 meters", 180.5)
        ]
        
        for input_str, expected in test_cases:
            result = self.ocr._normalize_altitude(input_str)
            assert result == expected, f"Input: {input_str}, Expected: {expected}, Got: {result}"
    
    def test_speed_normalization(self):
        """Testa normalização de velocidade"""
        test_cases = [
            ("18 km/h", 18.0),
            ("18km/h", 18.0),
            ("22.1 km/h", 22.1),
            ("22,1km/h", 22.1),
            ("Speed: 25 km/h", 25.0),
            ("15 kmh", 15.0)
        ]
        
        for input_str, expected in test_cases:
            result = self.ocr._normalize_speed(input_str)
            assert result == expected, f"Input: {input_str}, Expected: {expected}, Got: {result}"
    
    def test_gps_satellites_normalization(self):
        """Testa normalização de satélites GPS"""
        test_cases = [
            ("12 SAT", 12),
            ("12SAT", 12),
            ("12 sats", 12),
            ("GPS: 15 satellites", 15),
            ("8 sat", 8),
            ("Sats: 10", 10)
        ]
        
        for input_str, expected in test_cases:
            result = self.ocr._normalize_gps_satellites(input_str)
            assert result == expected, f"Input: {input_str}, Expected: {expected}, Got: {result}"
    
    def test_battery_percentage_normalization(self):
        """Testa normalização de porcentagem da bateria"""
        test_cases = [
            ("78%", 78),
            ("78 %", 78),
            ("Battery: 85%", 85),
            ("45%", 45),
            ("100%", 100)
        ]
        
        for input_str, expected in test_cases:
            result = self.ocr._normalize_battery_percentage(input_str)
            assert result == expected, f"Input: {input_str}, Expected: {expected}, Got: {result}"
    
    def test_invalid_inputs(self):
        """Testa entradas inválidas"""
        # Deve retornar valores padrão para entradas inválidas
        assert self.ocr._normalize_battery_voltage("invalid") == 0.0
        assert self.ocr._normalize_altitude("invalid") == 0.0
        assert self.ocr._normalize_speed("invalid") == 0.0
        assert self.ocr._normalize_gps_satellites("invalid") == 0
        assert self.ocr._normalize_battery_percentage("invalid") == 0

if __name__ == "__main__":
    pytest.main([__file__])