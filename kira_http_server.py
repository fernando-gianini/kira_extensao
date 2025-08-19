#!/usr/bin/env python3
"""
Kira HTTP Server - Servidor para download de relatórios
"""

import os
import sys
import logging
import json
from datetime import datetime
from aiohttp import web, web_response
import aiofiles
from dotenv import load_dotenv
from pilot_auth import pilot_auth
from logging_config import setup_logging, get_session_logger
from security_config import security

# Carregar configurações do .env
load_dotenv()

# Setup logging padronizado
setup_logging()
logger = logging.getLogger(__name__)

# Configuração
HTTP_HOST = os.getenv('KIRA_HTTP_HOST', '127.0.0.1')
HTTP_PORT = int(os.getenv('HTTP_PORT', '8770'))

sys.path.append('kira_web')
try:
    from core.kira_core import KiraCore
    logger.info("KiraCore importado com sucesso")
except Exception as e:
    logger.error(f"Erro ao importar KiraCore: {e}")
    KiraCore = None

def validate_request_auth(request):
    """Valida autenticação da requisição"""
    auth_header = request.headers.get('Authorization', '')
    if not auth_header.startswith('Bearer '):
        return False
    
    token = auth_header[7:]
    return security.validate_token(token)

async def handle_report_request(request):
    """Handler HTTP para download de relatórios"""
    # Validar autenticação
    if not validate_request_auth(request):
        logger.warning(f"Tentativa de acesso não autorizada: {request.remote}")
        return web_response.Response(text='Token inválido', status=401)
    
    pilot_id = request.query.get('pilot_id', 'pilot_001')
    flight_id = request.query.get('flight_id', 'flight_001')
    format_type = request.query.get('format', 'pdf')
    
    session_logger = get_session_logger(pilot_id=pilot_id, flight_id=flight_id)
    session_logger.info(f"Gerando relatório {format_type}")
    
    try:
        if KiraCore:
            try:
                kira_core = KiraCore()
                file_path = kira_core.generate_report(pilot_id, flight_id, format_type)
                session_logger.info(f"Relatório gerado: {file_path}")
            except Exception as init_error:
                session_logger.error(f"Erro ao inicializar KiraCore: {init_error}", exc_info=True)
                return web_response.Response(text=f'Erro de inicialização: {str(init_error)}', status=500)
            
            if os.path.exists(file_path):
                async with aiofiles.open(file_path, 'rb') as f:
                    content = await f.read()
                
                filename = os.path.basename(file_path)
                content_type = 'application/pdf' if format_type == 'pdf' else 'text/csv'
                
                return web_response.Response(
                    body=content,
                    content_type=content_type,
                    headers={
                        'Content-Disposition': f'attachment; filename="{filename}"',
                        'Access-Control-Allow-Origin': '*'
                    }
                )
            else:
                return web_response.Response(text='Arquivo não encontrado', status=404)
        else:
            # Gerar relatório mock sem KiraCore
            session_logger.warning("Gerando relatório mock - KiraCore indisponível")
            return await generate_mock_report(pilot_id, flight_id, format_type, session_logger)
            
    except Exception as e:
        session_logger.error(f"Erro ao gerar relatório: {e}", exc_info=True)
        return web_response.Response(text=f'Erro: {str(e)}', status=500)

def get_user_from_token(request):
    """Extrai usuário do token de autorização"""
    auth_header = request.headers.get('Authorization', '')
    if not auth_header.startswith('Bearer '):
        return None
    
    token = auth_header[7:]
    return pilot_auth.validate_google_token(token)

async def handle_pilot_me_get(request):
    """GET /pilot/me - Retorna dados do piloto logado"""
    # Validar token de app primeiro
    if not validate_request_auth(request):
        return web_response.Response(text='Token de app inválido', status=401)
    
    user_info = get_user_from_token(request)
    if not user_info:
        return web_response.Response(text='Token Google inválido', status=401)
    
    pilot_data = pilot_auth.load_pilot(user_info['sub'])
    
    # Atualizar informações do Google se necessário
    pilot_data['email'] = user_info['email']
    pilot_data['name'] = user_info['name']
    pilot_auth.save_pilot(user_info['sub'], pilot_data)
    
    return web_response.Response(
        text=json.dumps(pilot_data),
        content_type='application/json',
        headers={'Access-Control-Allow-Origin': '*'}
    )

async def handle_pilot_me_post(request):
    """POST /pilot/me - Atualiza preferências do piloto"""
    # Validar token de app primeiro
    if not validate_request_auth(request):
        return web_response.Response(text='Token de app inválido', status=401)
    
    user_info = get_user_from_token(request)
    if not user_info:
        return web_response.Response(text='Token Google inválido', status=401)
    
    try:
        data = await request.json()
        profile_data = data.get('profile', {})
        
        pilot_auth.update_profile(user_info['sub'], profile_data)
        
        return web_response.Response(
            text=json.dumps({'status': 'updated'}),
            content_type='application/json',
            headers={'Access-Control-Allow-Origin': '*'}
        )
    except Exception as e:
        return web_response.Response(text=f'Erro: {str(e)}', status=400)

async def handle_cors_preflight(request):
    """Handler para requisições CORS preflight"""
    origin = request.headers.get('Origin')
    headers = security.get_cors_headers(origin)
    return web_response.Response(headers=headers)

async def generate_mock_report(pilot_id, flight_id, format_type, session_logger=None):
    """Gera relatório mock quando KiraCore não disponível"""
    import os
    from datetime import datetime, timedelta
    
    reports_dir = os.path.join('reports', pilot_id)
    os.makedirs(reports_dir, exist_ok=True)
    
    if format_type == 'pdf':
        try:
            from reportlab.lib.pagesizes import A4
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
            from reportlab.lib.styles import getSampleStyleSheet
            
            file_path = os.path.join(reports_dir, f'{flight_id}.pdf')
            doc = SimpleDocTemplate(file_path, pagesize=A4)
            styles = getSampleStyleSheet()
            story = []
            
            story.append(Paragraph('Relatório de Voo - Kira', styles['Title']))
            story.append(Spacer(1, 20))
            story.append(Paragraph(f'Piloto: {pilot_id}', styles['Normal']))
            story.append(Paragraph(f'ID do Voo: {flight_id}', styles['Normal']))
            story.append(Paragraph(f'Data: {datetime.now().strftime("%d/%m/%Y %H:%M")}', styles['Normal']))
            story.append(Spacer(1, 20))
            story.append(Paragraph('Métricas:', styles['Heading2']))
            story.append(Paragraph('- Altitude Máxima: 180.5m', styles['Normal']))
            story.append(Paragraph('- Velocidade Média: 22.1 km/h', styles['Normal']))
            story.append(Paragraph('- Bateria Mínima: 45%', styles['Normal']))
            
            doc.build(story)
            content_type = 'application/pdf'
            
        except Exception as e:
            logger.error(f"Erro ao gerar PDF: {e}")
            # Fallback para texto
            file_path = os.path.join(reports_dir, f'{flight_id}.txt')
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(f"Relatório de Voo - Kira\n")
                f.write(f"Piloto: {pilot_id}\n")
                f.write(f"Data: {datetime.now().strftime('%d/%m/%Y %H:%M')}\n")
            content_type = 'text/plain'
        
    else:  # CSV
        file_path = os.path.join(reports_dir, f'{flight_id}.csv')
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write('timestamp,flight_id,pilot_id,type,content\n')
            f.write(f'{datetime.now().isoformat()},{flight_id},{pilot_id},chat,Kira qual a altitude atual?\n')
            f.write(f'{datetime.now().isoformat()},{flight_id},{pilot_id},response,Altitude atual: 150m\n')
        
        content_type = 'text/csv; charset=utf-8'
    
    async with aiofiles.open(file_path, 'rb') as f:
        content = await f.read()
    
    filename = os.path.basename(file_path)
    return web_response.Response(
        body=content,
        content_type=content_type,
        headers={
            'Content-Disposition': f'attachment; filename="{filename}"',
            'Access-Control-Allow-Origin': '*'
        }
    )

async def main():
    """Inicia o servidor HTTP"""
    app = web.Application()
    app.router.add_get('/report', handle_report_request)
    app.router.add_get('/pilot/me', handle_pilot_me_get)
    app.router.add_post('/pilot/me', handle_pilot_me_post)
    app.router.add_options('/report', handle_cors_preflight)
    app.router.add_options('/pilot/me', handle_cors_preflight)
    
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, HTTP_HOST, HTTP_PORT)
    await site.start()
    
    logger.info(f"Servidor HTTP iniciado em http://{HTTP_HOST}:{HTTP_PORT}")
    
    try:
        await asyncio.Future()  # Run forever
    except KeyboardInterrupt:
        logger.info("Servidor HTTP finalizado")

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())