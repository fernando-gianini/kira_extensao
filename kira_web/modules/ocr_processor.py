import cv2
import pytesseract
import numpy as np
import re
import json
import os
from PIL import Image
from typing import Dict, Optional, Tuple

class OCRProcessor:
    def __init__(self):
        self.config = '--oem 3 --psm 6 -l por'
        self.profiles = self.load_profiles()
        self.last_valid_metrics = {}
        self.frame_buffer = []  # Para suavização
        self.buffer_size = 5
        
    def preprocess_image(self, image):
        """Pré-processa imagem para melhor OCR"""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Redimensionar se muito pequena
        h, w = gray.shape
        if h < 100 or w < 100:
            gray = cv2.resize(gray, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
        
        # Denoising
        denoised = cv2.fastNlMeansDenoising(gray)
        
        # Threshold adaptativo
        thresh = cv2.adaptiveThreshold(
            denoised, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2
        )
        
        return thresh
    
    def extract_text(self, image):
        """Extrai texto da imagem"""
        try:
            processed = self.preprocess_image(image)
            text = pytesseract.image_to_string(processed, config=self.config)
            return text.strip()
        except Exception as e:
            return f"Erro OCR: {str(e)}"
    
    def extract_regions(self, image, regions):
        """Extrai texto de regiões específicas"""
        results = {}
        for name, (x, y, w, h) in regions.items():
            roi = image[y:y+h, x:x+w]
            text = self.extract_text(roi)
            results[name] = text
        return results
    
    def detect_numbers(self, image):
        """Detecta apenas números na imagem"""
        config = '--oem 3 --psm 6 -c tessedit_char_whitelist=0123456789.'
        processed = self.preprocess_image(image)
        return pytesseract.image_to_string(processed, config=config).strip()
    
    def load_profiles(self) -> Dict:
        """Carrega perfis de calibração"""
        profiles = {
            'default': {
                'rois': {
                    'battery': (10, 10, 100, 30),
                    'altitude': (10, 50, 100, 30),
                    'speed': (10, 90, 100, 30),
                    'gps': (10, 130, 100, 30)
                },
                'regex': {
                    'battery_v': r'(?P<value>\d+(?:\.\d+)?)\s?V',
                    'battery_pct': r'(?P<value>\d+(?:\.\d+)?)\s?%',
                    'altitude': r'(?P<value>\d+(?:\.\d+)?)\s?m',
                    'speed_kmh': r'(?P<value>\d+(?:\.\d+)?)\s?(?:km/h|kph)',
                    'speed_ms': r'(?P<value>\d+(?:\.\d+)?)\s?m/s',
                    'gps_sat': r'(?P<value>\d+)(?=\s?(?:sat|GPS|sats))'
                }
            }
        }
        return profiles
    
    def extract_metrics_from_frame(self, frame, profile='default') -> Dict:
        """Extrai métricas normalizadas do frame"""
        if profile not in self.profiles:
            profile = 'default'
        
        profile_config = self.profiles[profile]
        metrics = {}
        
        # Extrair texto de ROIs
        rois = profile_config.get('rois', {})
        roi_texts = self.extract_regions(frame, rois)
        
        # Aplicar regex para extrair valores
        regex_patterns = profile_config.get('regex', {})
        
        for metric_name, pattern in regex_patterns.items():
            value = self._extract_value_from_text(roi_texts, pattern)
            if value is not None:
                metrics[metric_name] = value
        
        # Normalizar unidades
        normalized = self._normalize_metrics(metrics)
        
        # Suavização
        smoothed = self._smooth_metrics(normalized)
        
        # Fallback para últimos valores válidos
        final_metrics = self._apply_fallback(smoothed)
        
        return {
            'battery_v': final_metrics.get('battery_v', 0.0),
            'battery_pct': final_metrics.get('battery_pct', 0),
            'altitude_m': final_metrics.get('altitude_m', 0.0),
            'speed_kmh': final_metrics.get('speed_kmh', 0.0),
            'gps_sat': final_metrics.get('gps_sat', 0),
            'confidence': 1.0,
            'timestamp': self._get_timestamp()
        }
    
    def _extract_value_from_text(self, roi_texts: Dict, pattern: str) -> Optional[float]:
        """Extrai valor numérico usando regex"""
        for roi_name, text in roi_texts.items():
            if not text:
                continue
            
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                try:
                    return float(match.group('value'))
                except (ValueError, KeyError):
                    continue
        return None
    
    def _normalize_metrics(self, metrics: Dict) -> Dict:
        """Normaliza unidades das métricas"""
        normalized = {}
        
        if 'battery_v' in metrics:
            normalized['battery_v'] = metrics['battery_v']
        if 'battery_pct' in metrics:
            normalized['battery_pct'] = int(metrics['battery_pct'])
        if 'altitude' in metrics:
            normalized['altitude_m'] = metrics['altitude']
        if 'speed_kmh' in metrics:
            normalized['speed_kmh'] = metrics['speed_kmh']
        elif 'speed_ms' in metrics:
            normalized['speed_kmh'] = metrics['speed_ms'] * 3.6
        if 'gps_sat' in metrics:
            normalized['gps_sat'] = int(metrics['gps_sat'])
        
        return normalized
    
    def _smooth_metrics(self, metrics: Dict) -> Dict:
        """Aplica suavização com média móvel"""
        self.frame_buffer.append(metrics)
        if len(self.frame_buffer) > self.buffer_size:
            self.frame_buffer.pop(0)
        
        if len(self.frame_buffer) < 2:
            return metrics
        
        smoothed = {}
        for key in metrics.keys():
            values = [frame.get(key, 0) for frame in self.frame_buffer if frame.get(key) is not None]
            if values:
                smoothed[key] = sum(values) / len(values)
        
        return smoothed
    
    def _apply_fallback(self, metrics: Dict) -> Dict:
        """Aplica fallback para valores inválidos"""
        final = {}
        
        for key, value in metrics.items():
            if value is not None and value > 0:
                final[key] = value
                self.last_valid_metrics[key] = value
            else:
                final[key] = self.last_valid_metrics.get(key, 0)
        
        return final
    
    def _get_timestamp(self) -> str:
        """Retorna timestamp atual"""
        from datetime import datetime
        return datetime.now().isoformat()