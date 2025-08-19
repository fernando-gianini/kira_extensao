// Content Script - Kira Extension
class KiraExtension {
  constructor() {
    this.panelOpen = false;
    this.isListening = false;
    this.recognition = null;
    this.voiceSettings = {
      lang: 'pt-BR',
      rate: 1.0,
      pitch: 1.0,
      voice: null
    };
    this.pilotId = null;
    this.googleToken = null;
    this.userProfile = null;
    this.connectionStatus = false;
    this.chatHistory = [];
    this.selectedProfile = 'default';
    this.messageListenerAdded = false;
    this.init();
  }

  async init() {
    this.panelOpen = false;
    
    this.createFAB();
    this.createPanel();
    this.initVoice();
    
    // Sempre mostrar login primeiro
    this.showLoginSection();
  }

  createFAB() {
    const fab = document.createElement('button');
    fab.className = 'kira-fab';
    fab.innerHTML = 'K';
    fab.title = 'Kira AI Copilot';
    
    fab.addEventListener('click', () => {
      this.togglePanel();
    });
    
    document.body.appendChild(fab);
    this.fab = fab;
  }

  createPanel() {
    const panel = document.createElement('div');
    panel.className = 'kira-panel';
    panel.innerHTML = `
      <div class="kira-panel-header">
        <span>Kira</span>
        <div class="kira-connection-status" title="Status da conexão">⚫</div>
        <button class="kira-panel-close">×</button>
      </div>
      <div class="kira-panel-content">
        <div class="kira-login-section" id="login-section">
          <div class="kira-section-title">Login Necessário</div>
          <button class="kira-login-btn" id="google-login-btn">
            <span class="google-icon">G</span>
            Entrar com Google
          </button>
        </div>
        
        <div class="kira-dashboard" id="dashboard" style="display: none;">
          <div class="kira-user-info" id="user-info" style="display: none;">
            <img class="kira-user-avatar" id="user-avatar" src="" alt="Avatar">
            <div class="kira-user-details">
              <div class="kira-user-name" id="user-name"></div>
              <div class="kira-user-email" id="user-email"></div>
            </div>
            <button class="kira-logout-btn" id="logout-btn">Sair</button>
          </div>
          
          <div class="kira-telemetry-cards">
            <div class="kira-card">
              <div class="kira-card-title">Total de Voos</div>
              <div class="kira-card-value" id="total-flights-value">--</div>
              <div class="kira-card-unit">voos</div>
            </div>
            <div class="kira-card">
              <div class="kira-card-title">Total de Horas</div>
              <div class="kira-card-value" id="total-hours-value">--</div>
              <div class="kira-card-unit">horas</div>
            </div>
            <div class="kira-card">
              <div class="kira-card-title">Voos (30 dias)</div>
              <div class="kira-card-value" id="monthly-flights-value">--</div>
              <div class="kira-card-unit">voos</div>
            </div>
            <div class="kira-card">
              <div class="kira-card-title">Horas (30 dias)</div>
              <div class="kira-card-value" id="monthly-hours-value">--</div>
              <div class="kira-card-unit">horas</div>
            </div>
          </div>
          
          <div class="kira-settings">
            <label for="profile-select">Perfil OCR:</label>
            <select id="profile-select" class="kira-profile-select">
              <option value="default">Padrão</option>
              <option value="dji">DJI</option>
              <option value="mission_planner">Mission Planner</option>
              <option value="ccs">CCS</option>
            </select>
          </div>
        </div>
        
        <div class="kira-chat-section">
          <div class="kira-section-title">Chat com Kira</div>
          <div class="kira-chat-messages" id="chat-messages">
            <div class="kira-welcome">Olá! Sou a Kira, sua copiloto de IA. Como posso ajudar?</div>
          </div>
          <div class="kira-input-container">
            <textarea class="kira-chat-input" placeholder="Digite sua mensagem..." rows="2"></textarea>
            <button class="kira-voice-btn" title="Comando de voz">🎙️</button>
            <button class="kira-send-btn" title="Enviar mensagem">📤</button>
          </div>
          <div class="kira-voice-status"></div>
        </div>
        
        <div class="kira-history-section">
          <div class="kira-section-title">Últimas Interações</div>
          <div class="kira-history-list" id="history-list">
            <div class="kira-no-history">Nenhuma interação ainda</div>
          </div>
        </div>
        
        <div class="kira-reports-section">
          <div class="kira-section-title">Relatórios</div>
          <div class="kira-report-buttons">
            <button class="kira-report-btn" id="download-pdf" title="Baixar relatório em PDF">📄 PDF</button>
            <button class="kira-report-btn" id="download-csv" title="Baixar relatório em CSV">📈 CSV</button>
          </div>
        </div>
      </div>
    `;
    
    // Event listeners
    const closeBtn = panel.querySelector('.kira-panel-close');
    closeBtn.addEventListener('click', () => {
      this.hidePanel();
    });
    
    const chatInput = panel.querySelector('.kira-chat-input');
    chatInput.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        const message = chatInput.value.trim();
        console.log('Tentando enviar:', message, 'PilotID:', this.pilotId);
        this.sendMessage(message);
        chatInput.value = '';
      }
    });
    
    const voiceBtn = panel.querySelector('.kira-voice-btn');
    voiceBtn.addEventListener('click', () => {
      this.toggleVoiceListening();
    });
    
    const sendBtn = panel.querySelector('.kira-send-btn');
    sendBtn.addEventListener('click', () => {
      const input = panel.querySelector('.kira-chat-input');
      const message = input.value.trim();
      console.log('Botão clicado:', message, 'PilotID:', this.pilotId);
      this.sendMessage(message);
      input.value = '';
    });
    
    const profileSelect = panel.querySelector('.kira-profile-select');
    profileSelect.addEventListener('change', () => {
      this.saveProfile(profileSelect.value);
    });
    
    const pdfBtn = panel.querySelector('#download-pdf');
    pdfBtn.addEventListener('click', () => {
      this.downloadReport('pdf');
    });
    
    const csvBtn = panel.querySelector('#download-csv');
    csvBtn.addEventListener('click', () => {
      this.downloadReport('csv');
    });
    
    const loginBtn = panel.querySelector('#google-login-btn');
    loginBtn.addEventListener('click', () => {
      this.handleGoogleLogin();
    });
    
    const logoutBtn = panel.querySelector('#logout-btn');
    logoutBtn.addEventListener('click', () => {
      this.handleLogout();
    });
    
    document.body.appendChild(panel);
    this.panel = panel;
  }

  togglePanel() {
    if (this.panelOpen) {
      this.hidePanel();
    } else {
      this.showPanel();
    }
  }

  showPanel() {
    this.panel.classList.add('kira-panel-open');
    this.panelOpen = true;
    this.saveState();
  }

  hidePanel() {
    this.panel.classList.remove('kira-panel-open');
    this.panelOpen = false;
    this.saveState();
  }

  async saveState() {
    await chrome.storage.local.set({ kiraPanelOpen: this.panelOpen });
  }

  sendMessage(message) {
    console.log('sendMessage chamado:', message, 'pilotId:', this.pilotId);
    
    if (!message) {
      console.log('Mensagem vazia');
      return;
    }
    
    // Verificar se está logado
    if (!this.pilotId) {
      console.log('Não logado');
      this.showDownloadStatus('Faça login primeiro!', 'error');
      return;
    }
    
    console.log('Enviando mensagem:', message);
    
    // Exibir mensagem do usuário
    this.displayMessage('user', message);
    this.addToHistory('user', message);
    
    // Enviar via WebSocket
    this.sendToBackend({
      type: 'chat',
      pilot_id: this.pilotId,
      payload: { text: message, profile: this.selectedProfile || 'default' }
    });
  }
  
  initWebSocket() {
    // Verificar status de conexão inicial
    setTimeout(() => {
      chrome.runtime.sendMessage({ action: 'get_connection_status' }, (response) => {
        if (chrome.runtime.lastError) {
          console.log('Service worker não responde:', chrome.runtime.lastError);
          this.updateConnectionStatus(false);
          return;
        }
        if (response) {
          this.updateConnectionStatus(response.connected);
        }
      });
    }, 1000);
    
    // Listener para mensagens do service worker (evitar duplicação)
    if (!this.messageListenerAdded) {
      chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
        if (request.action === 'websocket_message') {
          this.handleBackendMessage(request.data);
        } else if (request.action === 'connection_status') {
          this.updateConnectionStatus(request.connected);
        }
      });
      this.messageListenerAdded = true;
    }
    
    // Inscrever para estatísticas do piloto após conexão
    setTimeout(() => {
      if (this.pilotId) {
        this.sendToBackend({
          type: 'telemetry_subscribe',
          pilot_id: this.pilotId,
          payload: {}
        });
      }
    }, 2000);
  }
  
  sendToBackend(message) {
    // Adicionar token de autenticação se disponível
    if (this.googleToken) {
      message.auth_token = this.googleToken;
    }
    
    chrome.runtime.sendMessage({
      action: 'send_websocket',
      message: message,
      app_token: 'kira_dev_token_123456789'  // Token de app
    }, (response) => {
      if (chrome.runtime.lastError) {
        console.log('Erro ao enviar mensagem:', chrome.runtime.lastError);
        this.showBackendError('Service worker não disponível');
        return;
      }
      if (response && response.status === 'error') {
        this.showBackendError(response.error);
      }
    });
  }
  
  handleBackendMessage(data) {
    console.log('Resposta recebida:', data);
    
    if (data.type === 'chat') {
      const response = data.payload.text;
      this.displayMessage('assistant', response);
      this.addToHistory('assistant', response);
      this.speak(response);
    } else if (data.type === 'pilot_stats') {
      this.updateTelemetryCards(data.payload.stats);
    } else if (data.type === 'error') {
      this.showBackendError(data.payload.error);
    }
  }
  
  updateConnectionStatus(connected) {
    this.connectionStatus = connected;
    const statusEl = this.panel.querySelector('.kira-connection-status');
    if (connected) {
      statusEl.innerHTML = '🟢';
      statusEl.title = 'Conectado ao servidor Kira';
    } else {
      statusEl.innerHTML = '🔴';
      statusEl.title = 'Reconectando...';
      
      // Mostrar status de reconexão nos cards
      document.getElementById('total-flights-value').textContent = '--';
      document.getElementById('total-hours-value').textContent = '--';
      document.getElementById('monthly-flights-value').textContent = '--';
      document.getElementById('monthly-hours-value').textContent = '--';
    }
  }
  
  updateTelemetryCards(stats) {
    document.getElementById('total-flights-value').textContent = stats.total_flights || 0;
    document.getElementById('total-hours-value').textContent = (stats.total_hours || 0).toFixed(1);
    document.getElementById('monthly-flights-value').textContent = stats.monthly_flights || 0;
    document.getElementById('monthly-hours-value').textContent = (stats.monthly_hours || 0).toFixed(1);
    
    // Atualizar cores baseado na atividade
    this.updateCardColors(stats);
  }
  
  updateCardColors(stats) {
    const monthlyFlightsCard = document.getElementById('monthly-flights-value').parentElement;
    const monthlyHoursCard = document.getElementById('monthly-hours-value').parentElement;
    
    // Voos mensais: verde >= 10, amarelo >= 5, vermelho < 5
    monthlyFlightsCard.className = 'kira-card';
    if (stats.monthly_flights >= 10) monthlyFlightsCard.classList.add('kira-card-success');
    else if (stats.monthly_flights >= 5) monthlyFlightsCard.classList.add('kira-card-warning');
    else monthlyFlightsCard.classList.add('kira-card-danger');
    
    // Horas mensais: verde >= 20, amarelo >= 10, vermelho < 10
    monthlyHoursCard.className = 'kira-card';
    if (stats.monthly_hours >= 20) monthlyHoursCard.classList.add('kira-card-success');
    else if (stats.monthly_hours >= 10) monthlyHoursCard.classList.add('kira-card-warning');
    else monthlyHoursCard.classList.add('kira-card-danger');
  }
  
  displayMessage(role, message) {
    const messagesArea = document.getElementById('chat-messages');
    const messageEl = document.createElement('div');
    messageEl.className = `kira-message kira-message-${role}`;
    messageEl.innerHTML = `<strong>${role === 'user' ? 'Você' : 'Kira'}:</strong> ${message}`;
    messagesArea.appendChild(messageEl);
    messagesArea.scrollTop = messagesArea.scrollHeight;
  }
  
  addToHistory(role, message) {
    if (!this.chatHistory) {
      this.chatHistory = [];
    }
    
    const timestamp = new Date().toLocaleTimeString();
    this.chatHistory.push({ role, message, timestamp });
    
    // Manter apenas últimas 50 interações
    if (this.chatHistory.length > 50) {
      this.chatHistory.shift();
    }
    
    this.updateHistoryList();
  }
  
  updateHistoryList() {
    const historyList = document.getElementById('history-list');
    const recent = this.chatHistory.slice(-5).reverse();
    
    if (recent.length === 0) {
      historyList.innerHTML = '<div class="kira-no-history">Nenhuma interação ainda</div>';
      return;
    }
    
    historyList.innerHTML = recent.map(item => 
      `<div class="kira-history-item">
        <div class="kira-history-time">${item.timestamp}</div>
        <div class="kira-history-text">${item.role === 'user' ? 'Você' : 'Kira'}: ${item.message.substring(0, 50)}${item.message.length > 50 ? '...' : ''}</div>
      </div>`
    ).join('');
  }
  
  loadProfile() {
    const profileSelect = document.getElementById('profile-select');
    if (profileSelect) {
      profileSelect.value = this.selectedProfile;
    }
  }
  
  saveProfile(profile) {
    this.selectedProfile = profile;
    chrome.storage.local.set({ kiraProfile: profile });
  }
  
  loadChatHistory() {
    this.chatHistory.forEach(item => {
      this.displayMessage(item.role, item.message);
    });
    this.updateHistoryList();
  }
  
  async saveChatHistory() {
    await chrome.storage.local.set({ kiraChatHistory: this.chatHistory });
  }
  
  async checkGoogleAuth() {
    // Verificar se já tem dados salvos
    const result = await chrome.storage.local.get(['kiraGoogleToken', 'kiraUserProfile']);
    if (result.kiraGoogleToken && result.kiraUserProfile) {
      this.googleToken = result.kiraGoogleToken;
      this.userProfile = result.kiraUserProfile;
      this.pilotId = result.kiraUserProfile.sub;
      return true;
    }
    
    return false;
    
    // Código real OAuth2 (descomentado quando configurado)
    /*
    try {
      const token = await chrome.identity.getAuthToken({ interactive: false });
      if (token) {
        const userInfo = await this.getUserInfo(token);
        await this.saveAuthData(token, userInfo);
        return true;
      }
    } catch (error) {
      console.log('Não logado:', error);
    }
    */
    return false;
  }
  
  async handleGoogleLogin() {
    // Modo mock - simular login
    const mockUser = {
      sub: 'mock_user_123',
      email: 'teste@gmail.com',
      name: 'Usuário Teste',
      picture: 'https://via.placeholder.com/40'
    };
    
    const mockToken = 'mock_token_123';
    
    await this.saveAuthData(mockToken, mockUser);
    
    this.googleToken = mockToken;
    this.userProfile = mockUser;
    this.pilotId = mockUser.sub;
    
    await this.loadPilotData();
    this.showDashboard();
    this.initWebSocket();
    
    this.showDownloadStatus('Login mock realizado!', 'success');
    
    // Código real OAuth2 (descomentado quando configurado)
    /*
    try {
      const token = await chrome.identity.getAuthToken({ interactive: true });
      const userInfo = await this.getUserInfo(token);
      
      await this.saveAuthData(token, userInfo);
      
      this.googleToken = token;
      this.userProfile = userInfo;
      this.pilotId = userInfo.sub;
      
      await this.loadPilotData();
      this.showDashboard();
      this.initWebSocket();
      
    } catch (error) {
      console.error('Erro no login:', error);
      this.showDownloadStatus('Erro no login Google', 'error');
    }
    */
  }
  
  async getUserInfo(token) {
    const response = await fetch('https://www.googleapis.com/oauth2/v2/userinfo', {
      headers: { 'Authorization': `Bearer ${token}` }
    });
    return await response.json();
  }
  
  async saveAuthData(token, userInfo) {
    await chrome.storage.local.set({
      kiraGoogleToken: token,
      kiraUserProfile: userInfo
    });
  }
  
  async handleLogout() {
    try {
      if (this.googleToken) {
        await chrome.identity.removeCachedAuthToken({ token: this.googleToken });
      }
      
      await chrome.storage.local.remove(['kiraGoogleToken', 'kiraUserProfile']);
      
      this.googleToken = null;
      this.userProfile = null;
      this.pilotId = null;
      
      this.showLoginSection();
      
    } catch (error) {
      console.error('Erro no logout:', error);
    }
  }
  
  showDashboard() {
    const loginSection = document.getElementById('login-section');
    const dashboard = document.getElementById('dashboard');
    const userInfo = document.getElementById('user-info');
    
    if (loginSection) loginSection.style.display = 'none';
    if (dashboard) dashboard.style.display = 'block';
    if (userInfo) userInfo.style.display = 'flex';
    
    if (this.userProfile) {
      const userName = document.getElementById('user-name');
      const userEmail = document.getElementById('user-email');
      const userAvatar = document.getElementById('user-avatar');
      
      if (userName) userName.textContent = this.userProfile.name;
      if (userEmail) userEmail.textContent = this.userProfile.email;
      if (userAvatar) userAvatar.src = this.userProfile.picture;
    }
    
    // Inicializar WebSocket após mostrar dashboard
    this.initWebSocket();
  }
  
  showLoginSection() {
    const loginSection = document.getElementById('login-section');
    const dashboard = document.getElementById('dashboard');
    
    if (loginSection) loginSection.style.display = 'block';
    if (dashboard) dashboard.style.display = 'none';
    
    // Limpar dados
    this.googleToken = null;
    this.userProfile = null;
    this.pilotId = null;
  }
  
  async loadPilotData() {
    if (!this.googleToken) return;
    
    try {
      const response = await fetch('http://127.0.0.1:8770/pilot/me', {
        headers: { 
          'Authorization': `Bearer kira_dev_token_123456789`,
          'X-Google-Token': this.googleToken
        }
      });
      
      if (response.ok) {
        const pilotData = await response.json();
        this.voiceSettings = { ...this.voiceSettings, ...pilotData.profile?.voice };
        this.selectedProfile = pilotData.profile?.ocr_profile || 'default';
        this.chatHistory = pilotData.history || [];
        
        this.loadProfile();
        this.loadChatHistory();
      }
    } catch (error) {
      console.error('Erro ao carregar dados do piloto:', error);
    }
  }
  
  downloadReport(format) {
    const flightId = `flight_${Date.now()}`;
    const url = `http://127.0.0.1:8770/report?pilot_id=${this.pilotId}&flight_id=${flightId}&format=${format}`;
    
    // Usar fetch com token de autenticação
    fetch(url, {
      headers: {
        'Authorization': 'Bearer kira_dev_token_123456789'
      }
    })
      .then(response => {
        if (!response.ok) {
          throw new Error(`HTTP ${response.status}`);
        }
        return response.blob();
      })
      .then(blob => {
        // Verificar se o blob tem conteúdo
        if (blob.size === 0) {
          throw new Error('Arquivo vazio');
        }
        
        // Criar URL do blob e download
        const blobUrl = URL.createObjectURL(blob);
        const link = document.createElement('a');
        link.href = blobUrl;
        link.download = `kira_report_${flightId}.${format}`;
        link.style.display = 'none';
        
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
        
        // Limpar URL do blob após delay
        setTimeout(() => URL.revokeObjectURL(blobUrl), 1000);
        
        this.showDownloadStatus(`Relatório ${format.toUpperCase()} baixado!`);
      })
      .catch(error => {
        console.error('Erro no download:', error);
        this.showDownloadStatus(`Erro: ${error.message}`, 'error');
      });
  }
  
  showDownloadStatus(message, type = 'success') {
    const statusEl = document.createElement('div');
    statusEl.className = 'kira-download-status';
    statusEl.textContent = message;
    const bgColor = type === 'error' ? '#f44336' : '#4CAF50';
    statusEl.style.cssText = `
      position: fixed;
      top: 20px;
      right: 20px;
      background: ${bgColor};
      color: white;
      padding: 12px 20px;
      border-radius: 6px;
      font-size: 14px;
      z-index: 1000000;
      box-shadow: 0 4px 12px rgba(0,0,0,0.3);
    `;
    
    document.body.appendChild(statusEl);
    
    setTimeout(() => {
      if (statusEl.parentNode) {
        statusEl.parentNode.removeChild(statusEl);
      }
    }, 3000);
  }
  
  showBackendError(error) {
    const messagesArea = this.panel.querySelector('.kira-chat-messages');
    messagesArea.innerHTML += `<div style="color: red;"><strong>Erro:</strong> ${error}</div>`;
    messagesArea.scrollTop = messagesArea.scrollHeight;
  }
  
  initVoice() {
    if (!('webkitSpeechRecognition' in window) && !('SpeechRecognition' in window)) {
      this.showVoiceStatus('STT não disponível neste navegador', 'error');
      return;
    }
    
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    this.recognition = new SpeechRecognition();
    this.recognition.continuous = true;
    this.recognition.interimResults = true;
    this.recognition.lang = this.voiceSettings.lang;
    
    this.recognition.onstart = () => {
      this.showVoiceStatus('Ouvindo... Diga "Kira" seguido do comando', 'listening');
    };
    
    this.recognition.onresult = (event) => {
      this.handleSpeechResult(event);
    };
    
    this.recognition.onerror = (event) => {
      this.showVoiceStatus(`Erro: ${event.error}`, 'error');
      this.isListening = false;
      this.updateVoiceButton();
    };
    
    this.recognition.onend = () => {
      this.isListening = false;
      this.updateVoiceButton();
      this.showVoiceStatus('');
    };
  }
  
  toggleVoiceListening() {
    if (!this.recognition) {
      this.showVoiceStatus('Reconhecimento de voz não disponível', 'error');
      return;
    }
    
    if (this.isListening) {
      this.recognition.stop();
    } else {
      try {
        this.recognition.start();
        this.isListening = true;
        this.updateVoiceButton();
      } catch (error) {
        this.showVoiceStatus('Erro ao iniciar microfone. Verifique as permissões.', 'error');
      }
    }
  }
  
  handleSpeechResult(event) {
    let finalTranscript = '';
    
    for (let i = event.resultIndex; i < event.results.length; i++) {
      const transcript = event.results[i][0].transcript;
      if (event.results[i].isFinal) {
        finalTranscript += transcript;
      }
    }
    
    if (finalTranscript) {
      const lowerTranscript = finalTranscript.toLowerCase();
      const kiraIndex = lowerTranscript.indexOf('kira');
      
      if (kiraIndex !== -1) {
        const command = finalTranscript.substring(kiraIndex + 4).trim();
        if (command) {
          this.sendMessage(command);
          this.recognition.stop();
        }
      }
    }
  }
  
  speak(text) {
    if (!('speechSynthesis' in window)) {
      console.warn('TTS não disponível');
      return;
    }
    
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.lang = this.voiceSettings.lang;
    utterance.rate = this.voiceSettings.rate;
    utterance.pitch = this.voiceSettings.pitch;
    
    if (this.voiceSettings.voice) {
      utterance.voice = this.voiceSettings.voice;
    }
    
    speechSynthesis.speak(utterance);
  }
  
  updateVoiceButton() {
    const btn = this.panel.querySelector('.kira-voice-btn');
    if (this.isListening) {
      btn.innerHTML = '⏹️';
      btn.title = 'Parar escuta';
    } else {
      btn.innerHTML = '🎙️';
      btn.title = 'Ativar comando de voz';
    }
  }
  
  showVoiceStatus(message, type = '') {
    const status = this.panel.querySelector('.kira-voice-status');
    status.textContent = message;
    status.className = `kira-voice-status ${type}`;
  }
  
  async saveVoiceSettings() {
    await chrome.storage.local.set({ kiraVoiceSettings: this.voiceSettings });
  }
}

// Inicializar quando DOM estiver pronto
if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', () => {
    new KiraExtension();
  });
} else {
  new KiraExtension();
}