// Service Worker para Kira Extension
class KiraWebSocketClient {
  constructor() {
    this.ws = null;
    this.reconnectAttempts = 0;
    this.maxReconnectAttempts = 5;
    this.reconnectDelay = 1000;
    this.wsUrl = 'ws://127.0.0.1:8765?token=kira_dev_token_123456789';
    this.isConnected = false;
    
    this.connect();
  }
  
  connect() {
    try {
      this.ws = new WebSocket(this.wsUrl);
      
      this.ws.onopen = () => {
        console.log('Conectado ao servidor Kira');
        this.isConnected = true;
        this.reconnectAttempts = 0;
        this.notifyConnectionStatus(true);
      };
      
      this.ws.onmessage = (event) => {
        this.handleMessage(JSON.parse(event.data));
      };
      
      this.ws.onclose = () => {
        console.log('Desconectado do servidor Kira');
        this.isConnected = false;
        this.notifyConnectionStatus(false);
        this.scheduleReconnect();
      };
      
      this.ws.onerror = (error) => {
        console.error('Erro WebSocket:', error);
      };
      
    } catch (error) {
      console.error('Erro ao conectar:', error);
      this.scheduleReconnect();
    }
  }
  
  scheduleReconnect() {
    if (this.reconnectAttempts < this.maxReconnectAttempts) {
      const delay = this.reconnectDelay * Math.pow(2, this.reconnectAttempts);
      console.log(`Tentando reconectar em ${delay}ms...`);
      
      setTimeout(() => {
        this.reconnectAttempts++;
        this.connect();
      }, delay);
    }
  }
  
  sendMessage(message) {
    if (this.ws && this.ws.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify(message));
      return true;
    }
    return false;
  }
  
  handleMessage(data) {
    // Repassar mensagem para todas as abas
    chrome.tabs.query({}, (tabs) => {
      tabs.forEach(tab => {
        chrome.tabs.sendMessage(tab.id, {
          action: 'websocket_message',
          data: data
        }).catch(() => {});
      });
    });
  }
  
  notifyConnectionStatus(connected) {
    // Notificar todas as abas
    chrome.tabs.query({}, (tabs) => {
      tabs.forEach(tab => {
        chrome.tabs.sendMessage(tab.id, {
          action: 'connection_status',
          connected: connected
        }).catch(() => {});
      });
    });
  }
}

// Instância global do cliente WebSocket
let wsClient;

chrome.runtime.onInstalled.addListener(() => {
  console.log('Kira Extension instalada');
  setTimeout(() => {
    wsClient = new KiraWebSocketClient();
  }, 1000);
});

chrome.runtime.onStartup.addListener(() => {
  setTimeout(() => {
    wsClient = new KiraWebSocketClient();
  }, 1000);
});

// Inicializar imediatamente se não existir
if (!wsClient) {
  wsClient = new KiraWebSocketClient();
}

// Listener para mensagens do content script
chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
  if (request.action === 'send_websocket') {
    if (wsClient && wsClient.sendMessage(request.message)) {
      sendResponse({status: 'sent'});
    } else {
      sendResponse({status: 'error', error: 'WebSocket não conectado'});
    }
  } else if (request.action === 'get_connection_status') {
    sendResponse({connected: wsClient ? wsClient.isConnected : false});
  }
  
  return true; // Manter canal aberto para resposta assíncrona
});