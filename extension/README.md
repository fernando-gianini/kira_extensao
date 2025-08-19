# Kira Chrome Extension

## Instalação (Modo Desenvolvedor)

1. Abra Chrome e vá para `chrome://extensions/`
2. Ative "Modo do desenvolvedor" (canto superior direito)
3. Clique em "Carregar sem compactação"
4. Selecione a pasta `extension/`

## Funcionalidades Implementadas

- ✅ Botão flutuante (FAB) no canto inferior direito
- ✅ Painel lateral que abre/fecha ao clicar no FAB
- ✅ Persistência do estado (aberto/fechado) no storage local
- ✅ Interface básica com área de chat e placeholder de telemetria
- ✅ Input de chat com envio via Enter

## Estrutura

```
extension/
├── manifest.json           # Configuração da extensão
├── background/
│   └── service_worker.js   # Service worker (background)
├── content/
│   └── content.js          # Script injetado nas páginas
├── ui/
│   └── fab.css            # Estilos do FAB e painel
└── assets/
    ├── icon-16.png        # Ícones da extensão
    ├── icon-48.png
    └── icon-128.png
```

## Próximos Passos

- Integração com backend via WebSocket
- Implementação de STT/TTS com Web Speech API
- Dashboard de telemetria em tempo real
- Wake word "Kira"