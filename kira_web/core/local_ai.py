from transformers import pipeline, DataCollatorForSeq2Seq
from PyPDF2 import PdfReader
import requests
from bs4 import BeautifulSoup
import cv2
import torch
import os
from datasets import load_dataset
from transformers import AutoModelForSeq2SeqLM, AutoTokenizer, pipeline

# Verifica se a GPU está disponível
def check_gpu():
    print("Verificando disponibilidade da GPU...")
    gpu_available = torch.cuda.is_available()
    print(f"GPU disponível: {gpu_available}")
    return gpu_available

# Carrega o modelo Flan-T5
def load_model(model_name="google/flan-t5-base"):
    """Carrega o modelo Flan-T5 com suporte para tamanhos incompatíveis."""
    print("Carregando o modelo Flan-T5...")
    model = AutoModelForSeq2SeqLM.from_pretrained(model_name, ignore_mismatched_sizes=True)
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    return pipeline("text2text-generation", model=model, tokenizer=tokenizer, device=0 if torch.cuda.is_available() else -1)

# Função para gerar respostas
def ask_kira(prompt, generator):
    """Gera uma resposta para o prompt fornecido."""
    try:
        # Contexto para orientar o modelo
        context = (
            "Você é a Kira, uma assistente de IA para operações remotas. "
            "Seu objetivo é ajudar o usuário com respostas claras e úteis. "
            "Por favor, responda de forma profissional e objetiva.\n\n"
            f"Usuário: {prompt}\nKira:"
        )

        # Gera a resposta
        response = generator(
            context,
            max_new_tokens=50,
            num_return_sequences=1,
            temperature=0.6,
            top_k=50
        )
        return clean_response(response[0]["generated_text"].strip())
    except Exception as e:
        return f"Erro ao gerar resposta: {e}"

# Função para limpar a resposta
def clean_response(response):
    """Remove repetições e texto irrelevante da resposta."""
    lines = response.split("\n")
    cleaned_lines = []
    for line in lines:
        if line.strip() and line not in cleaned_lines:
            cleaned_lines.append(line.strip())
    return " ".join(cleaned_lines)

# Função para extrair texto de PDF
def extract_text_from_pdf(pdf_path):
    """Extrai texto de um arquivo PDF."""
    if not os.path.exists(pdf_path):
        return f"Erro: O arquivo {pdf_path} não foi encontrado."
    try:
        reader = PdfReader(pdf_path)
        text = ""
        for page in reader.pages:
            text += page.extract_text()
        return text
    except Exception as e:
        return f"Erro ao processar o PDF: {e}"

# Função para extrair texto de URL
def extract_text_from_url(url):
    """Extrai texto de uma página da web."""
    try:
        response = requests.get(url)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        return soup.get_text()
    except requests.exceptions.RequestException as e:
        return f"Erro ao acessar a URL {url}: {e}"

# Função para processar vídeo
def process_video(video_path):
    """Processa um vídeo e extrai frames."""
    if not os.path.exists(video_path):
        return f"Erro: O arquivo {video_path} não foi encontrado."
    try:
        cap = cv2.VideoCapture(video_path)
        frames = []
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break
            frames.append(frame)
        cap.release()
        return frames
    except Exception as e:
        return f"Erro ao processar o vídeo: {e}"

# Função para carregar a base de conhecimento
def load_knowledge_base():
    """Carrega a base de conhecimento."""
    knowledge_base = {}
    pdf_path = "manual_aeronave.pdf"
    if os.path.exists(pdf_path):
        knowledge_base["manual_aeronave"] = extract_text_from_pdf(pdf_path)
    else:
        print(f"Aviso: O arquivo {pdf_path} não foi encontrado.")
    return knowledge_base

# Função principal
if __name__ == "__main__":
    check_gpu()
    generator = load_model()
    knowledge_base = load_knowledge_base()

    print("Kira está pronta para responder!")
    while True:
        user_input = input("Você: ")
        if user_input.lower() in ["sair", "exit"]:
            print("Encerrando a Kira. Até mais!")
            break
        response = ask_kira(user_input, generator)
        print(f"Kira: {response}")