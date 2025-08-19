#!/usr/bin/env python3
"""
Dados de exemplo para testes - frame PNG fictício
"""

import base64
import os

# Frame PNG fictício codificado em base64 (1x1 pixel transparente)
SAMPLE_FRAME_BASE64 = """
iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChAI9jU77zgAAAABJRU5ErkJggg==
"""

# Dados OCR simulados para testes
SAMPLE_OCR_DATA = {
    "battery_voltage": "12.4V",
    "battery_percentage": "78%", 
    "altitude": "150 m",
    "speed": "22.1 km/h",
    "gps_satellites": "12 SAT",
    "confidence": 0.85,
    "timestamp": "2024-01-01T10:00:00"
}

# Métricas normalizadas esperadas
EXPECTED_NORMALIZED_METRICS = {
    "battery_v": 12.4,
    "battery_pct": 78,
    "altitude_m": 150.0,
    "speed_kmh": 22.1,
    "gps_sat": 12,
    "confidence": 0.85,
    "timestamp": "2024-01-01T10:00:00"
}

def create_sample_frame_file(output_path="sample_frame.png"):
    """Cria arquivo PNG de exemplo para testes"""
    frame_data = base64.b64decode(SAMPLE_FRAME_BASE64.strip())
    
    with open(output_path, 'wb') as f:
        f.write(frame_data)
    
    return output_path

def get_sample_ocr_texts():
    """Retorna lista de textos OCR para testes"""
    return [
        "Battery: 12.4V (78%)",
        "Altitude: 150m",
        "Speed: 22.1 km/h", 
        "GPS: 12 satellites",
        "Signal: Strong"
    ]

def get_sample_pilot_data():
    """Retorna dados de piloto para testes"""
    return {
        "google_id": "test_pilot_123",
        "email": "test@example.com",
        "name": "Test Pilot",
        "profile": {
            "voice": {"rate": 1.0, "pitch": 1.0, "lang": "pt-BR"},
            "ocr_profile": "mission_planner"
        },
        "history": [
            {
                "timestamp": "2024-01-01T10:00:00",
                "role": "user", 
                "text": "Kira, qual a altitude?"
            },
            {
                "timestamp": "2024-01-01T10:00:05",
                "role": "assistant",
                "text": "Altitude atual: 150 metros"
            }
        ],
        "flights": [
            {
                "flight_id": "flight_001",
                "date": "2024-01-01",
                "duration": 120,
                "metrics": EXPECTED_NORMALIZED_METRICS
            }
        ]
    }

if __name__ == "__main__":
    # Criar arquivo de exemplo
    current_dir = os.path.dirname(__file__)
    frame_path = os.path.join(current_dir, "sample_frame.png")
    create_sample_frame_file(frame_path)
    print(f"Arquivo de exemplo criado: {frame_path}")