# Teste do Sistema OAuth2 Google

## 1. Configurar Google Cloud Console

1. Acesse: https://console.cloud.google.com/
2. Crie um novo projeto ou selecione existente
3. Vá em "APIs & Services" > "Credentials"
4. Clique "Create Credentials" > "OAuth 2.0 Client IDs"
5. Tipo: "Chrome Extension"
6. Nome: "Kira Extension"
7. Application ID: cole o ID da extensão (encontre em chrome://extensions/)

## 2. Configurar Manifest

Substitua no manifest.json:
```json
"client_id": "SEU_CLIENT_ID_AQUI.apps.googleusercontent.com"
```

## 3. Testar Localmente (Modo Mock)

Para testar sem Google OAuth, use o modo mock: