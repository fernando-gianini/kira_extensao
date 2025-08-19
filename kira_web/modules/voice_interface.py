import streamlit as st
import streamlit.components.v1 as components

class VoiceInterface:
    def __init__(self):
        self.enabled = True
        self.wake_word = "kira"
        
    def render_voice_component(self):
        """Renderiza componente de voz Web Speech API"""
        voice_html = """
        <div id="voice-container">
            <button id="voice-btn" onclick="toggleVoice()">🎤 Ativar Voz</button>
            <div id="voice-status">Clique para ativar</div>
        </div>
        
        <script>
        let recognition;
        let isListening = false;
        
        if ('webkitSpeechRecognition' in window) {
            recognition = new webkitSpeechRecognition();
            recognition.continuous = true;
            recognition.interimResults = true;
            recognition.lang = 'pt-BR';
            
            recognition.onstart = function() {
                document.getElementById('voice-status').innerHTML = '🎤 Ouvindo...';
                isListening = true;
            };
            
            recognition.onresult = function(event) {
                let transcript = '';
                for (let i = event.resultIndex; i < event.results.length; i++) {
                    transcript += event.results[i][0].transcript;
                }
                
                // Detectar wake word "Kira"
                if (transcript.toLowerCase().includes('kira')) {
                    document.getElementById('voice-status').innerHTML = '✅ Kira ativada!';
                    
                    // Enviar para Streamlit
                    window.parent.postMessage({
                        type: 'voice_input',
                        text: transcript
                    }, '*');
                }
            };
            
            recognition.onerror = function(event) {
                document.getElementById('voice-status').innerHTML = '❌ Erro: ' + event.error;
            };
        }
        
        function toggleVoice() {
            if (!isListening) {
                recognition.start();
                document.getElementById('voice-btn').innerHTML = '⏹️ Parar Voz';
            } else {
                recognition.stop();
                document.getElementById('voice-btn').innerHTML = '🎤 Ativar Voz';
                document.getElementById('voice-status').innerHTML = 'Parado';
                isListening = false;
            }
        }
        
        // Text-to-Speech
        function speak(text) {
            if ('speechSynthesis' in window) {
                const utterance = new SpeechSynthesisUtterance(text);
                utterance.lang = 'pt-BR';
                utterance.rate = 0.9;
                speechSynthesis.speak(utterance);
            }
        }
        
        // Escutar mensagens do Streamlit
        window.addEventListener('message', function(event) {
            if (event.data.type === 'speak') {
                speak(event.data.text);
            }
        });
        </script>
        
        <style>
        #voice-container {
            padding: 10px;
            text-align: center;
            background: #f0f2f6;
            border-radius: 10px;
            margin: 10px 0;
        }
        
        #voice-btn {
            background: #ff4b4b;
            color: white;
            border: none;
            padding: 10px 20px;
            border-radius: 5px;
            cursor: pointer;
            font-size: 16px;
        }
        
        #voice-btn:hover {
            background: #ff6b6b;
        }
        
        #voice-status {
            margin-top: 10px;
            font-weight: bold;
        }
        </style>
        """
        
        components.html(voice_html, height=150)
    
    def speak(self, text):
        """Envia texto para síntese de fala"""
        if self.enabled:
            # JavaScript para TTS
            speak_js = f"""
            <script>
            window.parent.postMessage({{
                type: 'speak',
                text: '{text}'
            }}, '*');
            </script>
            """
            components.html(speak_js, height=0)
    
    def process_voice_input(self, transcript):
        """Processa entrada de voz"""
        # Remover wake word
        text = transcript.lower().replace(self.wake_word, "").strip()
        return text if text else transcript