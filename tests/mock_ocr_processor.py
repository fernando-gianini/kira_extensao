#!/usr/bin/env python3
"""
Mock do OCRProcessor para testes (sem dependência do cv2)
"""

import re
from datetime import datetime

class MockOCRProcessor:
    """Mock do OCRProcessor para testes unitários"""
    
    def _normalize_battery_voltage(self, text):
        """Normaliza voltagem da bateria"""
        try:
            # Extrair números com vírgula ou ponto
            match = re.search(r'(\d+[.,]?\d*)\s*[Vv]', text)
            if match:
                voltage_str = match.group(1).replace(',', '.')
                return float(voltage_str)
        except:
            pass
        return 0.0
    
    def _normalize_altitude(self, text):
        """Normaliza altitude"""
        try:
            match = re.search(r'(\d+[.,]?\d*)\s*m', text.lower())
            if match:
                alt_str = match.group(1).replace(',', '.')
                return float(alt_str)
        except:
            pass
        return 0.0
    
    def _normalize_speed(self, text):
        """Normaliza velocidade"""
        try:
            match = re.search(r'(\d+[.,]?\d*)\s*km', text.lower())
            if match:
                speed_str = match.group(1).replace(',', '.')
                return float(speed_str)
        except:
            pass
        return 0.0
    
    def _normalize_gps_satellites(self, text):
        """Normaliza número de satélites GPS"""
        try:
            # Buscar padrões: "12 SAT", "12 sats", "Sats: 10", "GPS: 15 satellites"
            patterns = [
                r'(\d+)\s*sat',  # "12 SAT", "12 sats"
                r'sats?:\s*(\d+)',  # "Sats: 10"
                r'gps:\s*(\d+)',  # "GPS: 15"
                r'(\d+)\s*satellites'  # "15 satellites"
            ]
            
            for pattern in patterns:
                match = re.search(pattern, text.lower())
                if match:
                    return int(match.group(1))
        except:
            pass
        return 0
    
    def _normalize_battery_percentage(self, text):
        """Normaliza porcentagem da bateria"""
        try:
            match = re.search(r'(\d+)\s*%', text)
            if match:
                return int(match.group(1))
        except:
            pass
        return 0