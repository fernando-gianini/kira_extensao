# Checklist de QA - Kira MVP

## 🎤 STT/TTS (Speech-to-Text / Text-to-Speech)

### STT - Reconhecimento de Voz
- [ ] **Idioma pt-BR**: Reconhece comandos em português brasileiro
- [ ] **Ativação por botão**: Microfone ativa ao clicar no botão
- [ ] **Feedback visual**: Botão muda de cor durante gravação
- [ ] **Comandos básicos**: Reconhece "altitude", "bateria", "velocidade", "GPS"
- [ ] **Ruído ambiente**: Funciona com ruído moderado de fundo
- [ ] **Timeout**: Para automaticamente após silêncio prolongado

### TTS - Síntese de Voz  
- [ ] **Voz pt-BR**: Responde em português brasileiro natural
- [ ] **Velocidade**: Velocidade de fala configurável (0.5x - 2x)
- [ ] **Tom**: Tom de voz configurável
- [ ] **Volume**: Volume adequado e controlável
- [ ] **Interrupção**: Para a fala ao receber nova mensagem
- [ ] **Acentuação**: Pronuncia corretamente acentos e caracteres especiais

## 🔌 Conectividade e Interface

### Painel da Extensão
- [ ] **Abertura**: Painel abre ao clicar no botão flutuante (K)
- [ ] **Fechamento**: Painel fecha ao clicar fora ou no X
- [ ] **Posicionamento**: Mantém posição fixa na tela
- [ ] **Responsividade**: Interface adapta a diferentes tamanhos de tela
- [ ] **Animações**: Transições suaves de abertura/fechamento
- [ ] **Z-index**: Aparece sobre outros elementos da página

### Reconexão WebSocket
- [ ] **Conexão inicial**: Conecta automaticamente ao abrir painel
- [ ] **Indicador visual**: Bolinha verde/vermelha mostra status
- [ ] **Reconexão automática**: Reconecta após perda de conexão
- [ ] **Timeout**: Tenta reconectar com backoff exponencial
- [ ] **Máximo de tentativas**: Para após 5 tentativas falhadas
- [ ] **Feedback de erro**: Mostra mensagem quando não consegue conectar

### Latência e Performance
- [ ] **Resposta de chat**: < 2 segundos para respostas simples
- [ ] **Carregamento inicial**: Painel abre em < 1 segundo
- [ ] **Uso de CPU**: Não impacta significativamente a navegação
- [ ] **Uso de memória**: Não causa vazamentos de memória
- [ ] **Múltiplas abas**: Funciona corretamente em várias abas
- [ ] **Longa duração**: Mantém estabilidade após horas de uso

## 📊 Geração de Relatórios

### Relatório PDF
- [ ] **Geração**: Cria arquivo PDF sem erros
- [ ] **Conteúdo**: Inclui dados do piloto, voo e métricas
- [ ] **Formatação**: Layout limpo e legível
- [ ] **Acentuação**: Caracteres especiais aparecem corretamente
- [ ] **Tamanho**: Arquivo não excede 5MB
- [ ] **Abertura**: PDF abre em visualizadores padrão

### Relatório CSV
- [ ] **Geração**: Cria arquivo CSV válido
- [ ] **Estrutura**: Headers corretos e dados organizados
- [ ] **Encoding**: UTF-8 para caracteres especiais
- [ ] **Separadores**: Vírgulas como separadores padrão
- [ ] **Timestamps**: Datas em formato ISO 8601
- [ ] **Importação**: Abre corretamente no Excel/Sheets

### Download e Armazenamento
- [ ] **Download automático**: Inicia download automaticamente
- [ ] **Nome do arquivo**: Nome descritivo com timestamp
- [ ] **Localização**: Salva na pasta Downloads padrão
- [ ] **Permissões**: Não requer permissões especiais
- [ ] **Múltiplos downloads**: Permite downloads simultâneos
- [ ] **Feedback**: Mostra status de sucesso/erro

## 🔐 Autenticação e Segurança

### Login Google OAuth2
- [ ] **Popup de login**: Abre janela de autenticação Google
- [ ] **Autorização**: Solicita apenas permissões necessárias
- [ ] **Token storage**: Armazena token de forma segura
- [ ] **Expiração**: Renova token automaticamente
- [ ] **Logout**: Limpa dados locais completamente
- [ ] **Múltiplas contas**: Funciona com troca de contas Google

### Validação de Tokens
- [ ] **Token de app**: Valida token de aplicação
- [ ] **Token Google**: Valida token OAuth2
- [ ] **Expiração**: Rejeita tokens expirados
- [ ] **Formato**: Valida formato dos tokens
- [ ] **Headers**: Envia tokens nos headers corretos
- [ ] **Logs de segurança**: Registra tentativas inválidas

## 💾 Persistência de Dados

### Histórico de Chat
- [ ] **Salvamento**: Salva mensagens automaticamente
- [ ] **Carregamento**: Restaura histórico ao reconectar
- [ ] **Limite**: Mantém apenas últimas 100 mensagens
- [ ] **Formato**: Timestamps e roles corretos
- [ ] **Encoding**: Suporta caracteres especiais
- [ ] **Limpeza**: Remove dados ao fazer logout

### Configurações do Usuário
- [ ] **Voz**: Salva preferências de TTS
- [ ] **Perfil OCR**: Mantém perfil selecionado
- [ ] **Tema**: Preserva configurações visuais
- [ ] **Sincronização**: Sincroniza entre sessões
- [ ] **Reset**: Permite resetar para padrões
- [ ] **Backup**: Dados não se perdem ao reinstalar

## 🧪 Testes Automatizados

### Cobertura de Testes
- [ ] **OCR normalization**: Todos os testes passam
- [ ] **Memory store**: Testes de persistência OK
- [ ] **WebSocket messages**: Validação de schemas OK
- [ ] **Cobertura > 80%**: Cobertura de código adequada
- [ ] **CI/CD**: Testes executam automaticamente
- [ ] **Performance**: Testes não demoram > 30s

### Dados de Teste
- [ ] **Dados fictícios**: Usa apenas dados de exemplo
- [ ] **Isolamento**: Testes não interferem entre si
- [ ] **Cleanup**: Limpa dados após cada teste
- [ ] **Determinístico**: Resultados consistentes
- [ ] **Edge cases**: Testa casos extremos
- [ ] **Erro handling**: Testa tratamento de erros

## ✅ Critérios de Aceitação Final

### Funcionalidade Básica
- [ ] **Chat funcional**: Envia e recebe mensagens
- [ ] **Voz bidirecional**: STT e TTS funcionam
- [ ] **Relatórios**: PDF e CSV são gerados
- [ ] **Autenticação**: Login/logout funcionam
- [ ] **Persistência**: Dados são salvos corretamente

### Qualidade e Estabilidade
- [ ] **Sem crashes**: Não trava em uso normal
- [ ] **Sem vazamentos**: Não consome memória excessiva
- [ ] **Cross-browser**: Funciona no Chrome
- [ ] **Logs limpos**: Sem erros no console
- [ ] **Documentação**: README atualizado

### Segurança
- [ ] **Tokens seguros**: Não expostos no código
- [ ] **CORS configurado**: Apenas origens permitidas
- [ ] **Validação**: Entrada validada no backend
- [ ] **Logs de auditoria**: Tentativas inválidas logadas
- [ ] **Dados sensíveis**: Não logados em plain text

---

## 📝 Como Executar o QA

1. **Preparação**:
   ```bash
   make install
   make dev
   ```

2. **Testes Automatizados**:
   ```bash
   make test
   ```

3. **Testes Manuais**:
   - Instalar extensão no Chrome
   - Seguir checklist item por item
   - Documentar problemas encontrados

4. **Relatório Final**:
   - Marcar itens concluídos ✅
   - Listar problemas pendentes ❌
   - Definir prioridades de correção