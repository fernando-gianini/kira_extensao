#!/usr/bin/env python3
"""
Kira MVP - Site Institucional Profissional
"""
import os
import sys
import streamlit as st

# Adiciona o diretório pai ao PYTHONPATH para garantir que o módulo 'core' seja encontrado
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from core.kira_core import KiraCore

# Inicializa o KiraCore
kira = KiraCore()

# Configuração da interface do Streamlit
st.set_page_config(page_title="Kira MVP", layout="wide")

# Carrega o estilo CSS
css_path = os.path.join(os.path.dirname(__file__), "../assets/styles.css")
if os.path.exists(css_path):
    with open(css_path) as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
else:
    st.warning("Arquivo de estilo CSS não encontrado.")

# Interface principal
st.title("Kira MVP - Site Institucional")
st.write("Bem-vindo ao Kira MVP!")

# Entrada de texto para interação
user_input = st.text_input("Digite sua mensagem para a Kira:")

if st.button("Enviar"):
    if user_input.strip():
        response = kira.interact_with_voice(user_input)
        st.write(f"Kira: {response}")
    else:
        st.warning("Por favor, insira uma mensagem antes de enviar.")

# Logs
log_file_path = os.path.join(os.path.dirname(__file__), "../logs/kira_logs.txt")
os.makedirs(os.path.dirname(log_file_path), exist_ok=True)

with open(log_file_path, "a") as log_file:
    log_file.write(f"Usuário: {user_input}\n")
    log_file.write(f"Kira: {response}\n")