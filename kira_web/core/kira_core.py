import sys
import os
import logging
import json
from logging_config import setup_logging, get_session_logger
from modules.ocr_processor import OCRProcessor
from modules.screen_capture import ScreenCapture
from modules.voice_interface import VoiceInterface
from modules.ai_copilot_engine import CopilotAIEngine
import openai
import tempfile
from core.local_ai import ask_kira
# Adiciona a pasta 'modules' ao PYTHONPATH
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'modules')))

# Configuração de logging padronizado
setup_logging()

class KiraCore:
    def __init__(self):
        # Configuração inicial
        self.pilot_id = os.getenv("DEFAULT_PILOT_ID", "pilot_001")
        self.ocr_processor = OCRProcessor()
        self.screen_capture = ScreenCapture()
        self.voice_interface = VoiceInterface()
        self.copilot_engine = CopilotAIEngine()

        # Dados de voo
        self.flight_data = {
            "battery": None,
            "gps": None,
            "altitude": None,
            "speed": None
        }

        # Memória do piloto
        self.memory_file = f"pilot_{self.pilot_id}.json"
        self.memory = self.load_memory()

        # Inicializa a base de conhecimento
        self.knowledge_base = {}

        logging.info("KiraCore inicializado com sucesso.")


    def load_memory(self):
        """Carrega a memória do piloto a partir de um arquivo JSON."""
        if os.path.exists(self.memory_file):
            try:
                with open(self.memory_file, "r") as file:
                    return json.load(file)
            except Exception as e:
                logging.error(f"Erro ao carregar memória do piloto: {e}")
        return {"history": [], "preferences": {}}

    def save_memory(self):
        """Salva a memória do piloto em um arquivo JSON."""
        try:
            with open(self.memory_file, "w") as file:
                json.dump(self.memory, file, indent=4)
        except Exception as e:
            logging.error(f"Erro ao salvar memória do piloto: {e}")

    def add_to_history(self, role, message):
        """Adiciona uma interação ao histórico do piloto."""
        self.memory["history"].append({"role": role, "message": message})
        self.save_memory()

    def capture_and_process_frame(self):
        """Captura um frame da tela e processa os dados de voo via OCR."""
        session_logger = get_session_logger(pilot_id=self.pilot_id)
        
        try:
            # Captura o frame
            frame = self.screen_capture.capture_frame()
            session_logger.info("Frame capturado")

            # Processa o frame com OCR
            ocr_data = self.ocr_processor.process_frame(frame)
            session_logger.info("OCR processado")

            # Atualiza os dados de voo
            self.flight_data = self._parse_ocr_data(ocr_data)
            session_logger.info(f"Dados de voo atualizados: {self.flight_data}")

        except Exception as e:
            session_logger.error(f"Erro ao capturar e processar frame: {e}", exc_info=True)

    def _parse_ocr_data(self, ocr_data):
        """Converte os dados OCR em um formato estruturado."""
        # Exemplo de regex ou parsing para separar valores numéricos e unidades
        parsed_data = {
            "battery": ocr_data.get("battery"),
            "gps": ocr_data.get("gps"),
            "altitude": ocr_data.get("altitude"),
            "speed": ocr_data.get("speed")
        }
        return parsed_data

    def generate_report(self, pilot_id, flight_id, format='pdf'):
        """Gera relatório de voo em PDF ou CSV"""
        import os
        from datetime import datetime
        
        # Criar diretório de relatórios
        reports_dir = os.path.join('reports', pilot_id)
        os.makedirs(reports_dir, exist_ok=True)
        
        # Obter dados do voo
        flight_data = self._get_flight_session_data(flight_id)
        
        if format.lower() == 'pdf':
            return self._generate_pdf_report(reports_dir, flight_id, flight_data)
        elif format.lower() == 'csv':
            return self._generate_csv_report(reports_dir, flight_id, flight_data)
        else:
            raise ValueError("Formato deve ser 'pdf' ou 'csv'")
    
    def _get_flight_session_data(self, flight_id):
        """Obtém dados da sessão de voo"""
        from datetime import datetime, timedelta
        import random
        
        # Dados simulados - em produção viria do banco/arquivo
        return {
            'flight_id': flight_id,
            'pilot_id': self.pilot_id,
            'start_time': datetime.now() - timedelta(hours=2),
            'end_time': datetime.now(),
            'duration_minutes': 120,
            'interactions': [
                {'timestamp': datetime.now() - timedelta(minutes=90), 'type': 'chat', 'text': 'Kira, qual a altitude atual?'},
                {'timestamp': datetime.now() - timedelta(minutes=85), 'type': 'response', 'text': 'Altitude atual: 150m'},
                {'timestamp': datetime.now() - timedelta(minutes=60), 'type': 'voice', 'text': 'Kira, verificar bateria'},
                {'timestamp': datetime.now() - timedelta(minutes=55), 'type': 'response', 'text': 'Bateria em 78%'}
            ],
            'metrics_summary': {
                'max_altitude': 180.5,
                'avg_altitude': 145.2,
                'min_altitude': 95.0,
                'max_speed': 35.8,
                'avg_speed': 22.1,
                'min_speed': 0.0,
                'avg_battery': 65,
                'min_battery': 45
            }
        }
    
    def _generate_pdf_report(self, reports_dir, flight_id, data):
        """Gera relatório em PDF"""
        try:
            from reportlab.lib.pagesizes import A4
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib.units import inch
            from reportlab.lib import colors
            
            file_path = os.path.join(reports_dir, f'{flight_id}.pdf')
            doc = SimpleDocTemplate(file_path, pagesize=A4)
            styles = getSampleStyleSheet()
            story = []
            
            # Capa
            title_style = ParagraphStyle('CustomTitle', parent=styles['Heading1'], fontSize=24, spaceAfter=30)
            story.append(Paragraph('Relatório de Voo - Kira', title_style))
            story.append(Spacer(1, 20))
            
            # Informações do voo
            info_data = [
                ['Piloto:', data['pilot_id']],
                ['ID do Voo:', data['flight_id']],
                ['Data/Hora Início:', data['start_time'].strftime('%d/%m/%Y %H:%M')],
                ['Data/Hora Fim:', data['end_time'].strftime('%d/%m/%Y %H:%M')],
                ['Duração:', f"{data['duration_minutes']} minutos"]
            ]
            
            info_table = Table(info_data, colWidths=[2*inch, 3*inch])
            info_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 12),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            
            story.append(info_table)
            story.append(Spacer(1, 30))
            
            # Resumo das métricas
            story.append(Paragraph('Resumo das Métricas', styles['Heading2']))
            story.append(Spacer(1, 12))
            
            metrics = data['metrics_summary']
            metrics_data = [
                ['Métrica', 'Mínimo', 'Médio', 'Máximo'],
                ['Altitude (m)', f"{metrics['min_altitude']:.1f}", f"{metrics['avg_altitude']:.1f}", f"{metrics['max_altitude']:.1f}"],
                ['Velocidade (km/h)', f"{metrics['min_speed']:.1f}", f"{metrics['avg_speed']:.1f}", f"{metrics['max_speed']:.1f}"],
                ['Bateria (%)', f"{metrics['min_battery']}", f"{metrics['avg_battery']}", '--']
            ]
            
            metrics_table = Table(metrics_data, colWidths=[2*inch, 1*inch, 1*inch, 1*inch])
            metrics_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            
            story.append(metrics_table)
            story.append(Spacer(1, 30))
            
            # Tabela de interações
            story.append(Paragraph('Histórico de Interações', styles['Heading2']))
            story.append(Spacer(1, 12))
            
            interactions_data = [['Horário', 'Tipo', 'Conteúdo']]
            for interaction in data['interactions']:
                interactions_data.append([
                    interaction['timestamp'].strftime('%H:%M:%S'),
                    interaction['type'].title(),
                    interaction['text'][:50] + '...' if len(interaction['text']) > 50 else interaction['text']
                ])
            
            interactions_table = Table(interactions_data, colWidths=[1*inch, 1*inch, 3.5*inch])
            interactions_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            
            story.append(interactions_table)
            
            # Gerar PDF
            doc.build(story)
            return file_path
            
        except ImportError:
            # Fallback se ReportLab não estiver disponível
            file_path = os.path.join(reports_dir, f'{flight_id}.txt')
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(f"Relatório de Voo - {data['flight_id']}\n")
                f.write(f"Piloto: {data['pilot_id']}\n")
                f.write(f"Duração: {data['duration_minutes']} minutos\n\n")
                f.write("Interações:\n")
                for interaction in data['interactions']:
                    f.write(f"{interaction['timestamp'].strftime('%H:%M:%S')} - {interaction['type']}: {interaction['text']}\n")
            return file_path
    
    def _generate_csv_report(self, reports_dir, flight_id, data):
        """Gera relatório em CSV"""
        import csv
        
        file_path = os.path.join(reports_dir, f'{flight_id}.csv')
        
        with open(file_path, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            
            # Cabeçalho
            writer.writerow(['timestamp', 'flight_id', 'pilot_id', 'type', 'content', 'metrics'])
            
            # Dados das interações
            for interaction in data['interactions']:
                writer.writerow([
                    interaction['timestamp'].isoformat(),
                    data['flight_id'],
                    data['pilot_id'],
                    interaction['type'],
                    interaction['text'],
                    ''
                ])
            
            # Resumo das métricas
            metrics = data['metrics_summary']
            writer.writerow([
                data['end_time'].isoformat(),
                data['flight_id'],
                data['pilot_id'],
                'metrics_summary',
                'Flight summary',
                f"max_alt:{metrics['max_altitude']};avg_alt:{metrics['avg_altitude']};max_speed:{metrics['max_speed']};avg_speed:{metrics['avg_speed']}"
            ])
        
        return file_path
    
    def get_flight_data(self, profile='default'):
        """Retorna os dados de voo mais recentes via OCR"""
        session_logger = get_session_logger(pilot_id=self.pilot_id)
        
        try:
            # Captura frame atual
            frame = self.screen_capture.capture_frame()
            session_logger.info(f"Obtendo dados de voo com perfil: {profile}")
            
            # Extrai métricas usando OCR com perfil
            metrics = self.ocr_processor.extract_metrics_from_frame(frame, profile)
            session_logger.info("Métricas extraídas via OCR")
            
            # Atualiza dados internos
            self.flight_data = {
                'battery': f"{metrics['battery_pct']}% ({metrics['battery_v']}V)",
                'altitude': f"{metrics['altitude_m']}m",
                'speed': f"{metrics['speed_kmh']} km/h",
                'gps': f"{metrics['gps_sat']} sats"
            }
            
            return metrics
            
        except Exception as e:
            session_logger.error(f"Erro ao obter dados de voo: {e}", exc_info=True)
            session_logger.info("Usando dados simulados")
            # Retorna dados simulados em caso de erro
            return {
                'battery_v': 12.4,
                'battery_pct': 78,
                'altitude_m': 93.0,
                'speed_kmh': 18.5,
                'gps_sat': 12,
                'confidence': 0.5,
                'timestamp': self.ocr_processor._get_timestamp()
            }

    def process_voice_command(self):
        """Processa comandos de voz detectados."""
        transcript = self.listen_for_command()
        if transcript:
            transcript = transcript.lower()
            try:
                # Substitui a chamada à OpenAI pelo modelo local
                response = ask_kira(f"Kira, {transcript}")
            except Exception as e:
                logging.error(f"Erro ao processar o comando com o modelo local: {e}")
                response = "Desculpe, não consegui processar o comando no momento."
            
            self.add_to_history("user", transcript)
            self.add_to_history("assistant", response)
            self.speak(response)  # Responder por voz
            return response
        return "Desculpe, não consegui processar o comando."

    def process_pdf(self, pdf_file):
        """Processa um arquivo PDF e extrai o texto."""
        try:
            reader = PdfReader(pdf_file)
            text = ""
            for page in reader.pages:
                text += page.extract_text()
            return text
        except Exception as e:
            logging.error(f"Erro ao processar PDF: {e}")
            return "Erro ao processar o PDF."

    def process_image(self, image_file):
        """Processa uma imagem e extrai informações relevantes."""
        try:
            image = Image.open(image_file)
            # Aqui você pode adicionar OCR para extrair texto da imagem
            return "Imagem processada com sucesso!"
        except Exception as e:
            logging.error(f"Erro ao processar imagem: {e}")
            return "Erro ao processar a imagem."

    def add_to_knowledge_base(self, key, text):
        """Adiciona texto à base de conhecimento."""
        self.knowledge_base[key] = text
        logging.info(f"Texto adicionado à base de conhecimento com a chave: {key}")

    def get_knowledge_base(self):
        """Retorna a base de conhecimento."""
        return self.knowledge_base

    def send_text_command(self, command):
        """Processa um comando de texto."""
        session_logger = get_session_logger(pilot_id=self.pilot_id)
        command = command.lower()
        
        session_logger.info(f"Processando comando: {command[:50]}...")
        
        try:
            response = ask_kira(command)
            session_logger.info("Resposta gerada via IA local")
        except Exception as e:
            session_logger.error(f"Erro ao processar comando com IA local: {e}", exc_info=True)
            response = "Desculpe, não consegui processar o comando no momento."
    
        self.add_to_history("user", command)
        self.add_to_history("assistant", response)
        return response
    
    def get_pilot_stats(self):
        """Retorna estatísticas do piloto"""
        return {
            'total_flights': 127,
            'total_hours': 45.8,
            'monthly_flights': 8,
            'monthly_hours': 12.3,
            'timestamp': datetime.now().isoformat()
        }

    def process_screen(self):
        # Captura e processa a tela
        screen_data = self.screen_capture.capture()
        processed_text = self.ocr_processor.process(screen_data)
        return processed_text

    def interact_with_voice(self, input_text):
        # Interage com o usuário via interface de voz
        response = self.copilot_engine.generate_response(input_text)
        self.voice_interface.speak(response)
        return response

# Inicialização do KiraCore para testes
if __name__ == "__main__":
    kira_core = KiraCore()
    kira_core.capture_and_process_frame()
    print(kira_core.get_flight_data())