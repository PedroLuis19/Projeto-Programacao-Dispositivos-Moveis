# MedConsu

Plataforma mobile full-stack para agendamento de consultas médicas, registro de prontuário e emissão digital de documentos clínicos (atestados, receitas e recomendações), com fluxos dedicados para **Pacientes** e **Médicos**.

---

## Funcionalidades Principais

### Perfil Paciente
* **Busca de Médicos:** Pesquisa por nome, especialidade ou local de atendimento, com exibição da foto de perfil e indicador de disponibilidade em tempo real (*Em expediente* / *Fora de expediente*).
* **Solicitação e Acompanhamento de Consultas:** Envio de solicitações com mensagem personalizada, visualização de respostas médicas, modalidade (*Presencial* ou *Online*), endereço/link, data agendada e cancelamento (respeitando antecedência mínima de 24h).
* **Documentos Clínicos:** Listagem de receitas, atestados e recomendações recebidos, com busca por texto, filtros por categoria e visualizador em tela cheia com controle de zoom (`100%` a `400%`).
* **Privacidade de Prontuário:** Controle de consentimento para autorizar ou revogar o acesso de médicos ao histórico de consultas concluídas.
* **Perfil e Notificações:** Edição de dados pessoais, upload de foto de perfil (câmera ou galeria) com visualização ampliada, central de notificações e logout seguro.

### Perfil Médico
* **Gestão de Horários e Local:** Configuração do endereço de atendimento e grade semanal de expedientes (segunda a domingo).
* **Gestão de Consultas:** Filtragem por status (*Pendentes*, *Aceitas*, *Concluídas*), resposta a solicitações com definição de data/hora, modalidade e local/link, cancelamento e conclusão com registro permanente de **diagnóstico** e **anotações do prontuário** nos cards concluídos.
* **Emissão de Documentos:** Busca de pacientes por CPF com seleção de consulta concluída (`#ID`), captura ou seleção de imagem via câmera/galeria e classificação como *Receita*, *Atestado* ou *Recomendação*.
* **Perfil Profissional:** Edição de dados pessoais, especialidade, CRM, RQE, descrição profissional e foto de perfil com zoom.

---

## Tecnologias Utilizadas

### Mobile (Frontend)
| Tecnologia | Finalidade |
| :--- | :--- |
| **React Native + Expo (SDK 54)** | Framework multiplataforma Android/iOS |
| **Expo Router** | Navegação baseada em sistema de arquivos (Stack e Tabs) |
| **TypeScript** | Tipagem estática no código mobile |
| **Axios** | Comunicação HTTP com a API REST e envio `multipart/form-data` |
| **expo-image-picker** | Captura de fotos pela câmera e seleção pela galeria |
| **expo-notifications** | Registro de token push e disparo de notificações nativas/locais |
| **expo-secure-store** | Armazenamento criptografado do token JWT no dispositivo |
| **@react-native-community/datetimepicker** | Seletor nativo de data e hora para agendamento de consultas |
| **@expo/vector-icons (Feather)** | Biblioteca de ícones da interface |

### API (Backend)
| Tecnologia | Finalidade |
| :--- | :--- |
| **Python + FastAPI** | Construção da API REST assíncrona com validação automática |
| **Uvicorn** | Servidor ASGI para execução da API |
| **SQLAlchemy** | ORM para modelagem e persistência relacional |
| **Pydantic** | Validação de schemas de entrada e saída |
| **JWT (Bearer Token)** | Autenticação stateless e controle de acesso por perfil (`paciente` / `medico`) |
| **httpx** | Envio de Push Notifications para os servidores da Expo |
| **FastAPI StaticFiles** | Exposição de fotos de perfil e documentos via `/uploads` com URL dinâmica |

### Banco de Dados
| Tecnologia | Finalidade |
| :--- | :--- |
| **PostgreSQL** | Armazenamento relacional de usuários, consultas, documentos, notificações e consentimentos |

---

## Requisitos para Usar o Sistema

### 1. Requisitos do Servidor / Ambiente de Desenvolvimento
* **Python** `3.10` ou superior (com `pip` e `venv`).
* **Node.js** `18.x` LTS ou superior (com `npm`).
* **PostgreSQL** `14` ou superior (instalação local ou serviço gerenciado em nuvem).
* **Git** para clonagem e versionamento do repositório.

### 2. Requisitos do Dispositivo Móvel
* Smartphone **Android** (Android 8.0+) ou **iOS** (iOS 13.4+) com o aplicativo **Expo Go** instalado — ou um emulador Android configurado via Android Studio.
* **Mesma rede Wi-Fi:** O smartphone e o computador que executa o backend precisam estar conectados à mesma rede local para que o app acesse a API e carregue as imagens de `/uploads`.
* **Porta `8000` liberada** no firewall da máquina servidora para conexões da rede local.

### 3. Permissões Solicitadas no Dispositivo
Para o funcionamento completo de todos os módulos, o usuário deve conceder:
* **Câmera:** Fotografia de receitas, atestados, recomendações e foto de perfil.
* **Galeria / Mídia:** Seleção de imagens já salvas no aparelho.
* **Notificações:** Recebimento de alertas sobre novas solicitações, respostas, cancelamentos, conclusões e documentos recebidos.

---

## Estrutura do Projeto

```text
MedConsu/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── routes.py          # Endpoints REST (/v1/*)
│   │   ├── core/
│   │   │   ├── config.py          # Configurações e diretório de uploads
│   │   │   ├── security.py        # Hash de senha e JWT
│   │   │   └── timezone.py        # Cálculo de expediente em tempo real
│   │   ├── db/
│   │   │   └── session.py         # Conexão SQLAlchemy + PostgreSQL
│   │   ├── models/
│   │   │   └── entities.py        # Modelos ORM e Enums
│   │   ├── schemas/
│   │   │   └── schemas.py         # Schemas Pydantic
│   │   ├── services/
│   │   │   └── regras.py          # Regras de negócio (CPF, antecedência 24h)
│   │   └── main.py                # Inicialização do FastAPI e mount /uploads
│   └── uploads/                   # Arquivos enviados (documentos e avatares)
└── mobile/
    └── medcon-mobile/
        ├── app/
        │   ├── (auth)/            # Login e cadastros
        │   ├── (paciente)/        # Pesquisa, Documentos, Consultas
        │   ├── (medico)/          # Horários, Documentos, Consultas
        │   ├── criar-documento.tsx
        │   ├── medico-detalhes.tsx
        │   ├── notificacoes.tsx
        │   ├── perfil.tsx
        │   └── responder-consulta.tsx
        ├── components/
        │   └── UserAvatar.tsx     # Avatar reutilizável com fallback
        ├── services/
        │   ├── api.ts             # Instância Axios e interceptors JWT
        │   └── notifications.ts   # Notificações locais Expo
        └── app.json
```

---

## Como Executar o Projeto

### 1. Configurar e Rodar o Backend

```bash
cd backend

# Criar e ativar ambiente virtual
python3 -m venv .venv
source .venv/bin/activate        # Linux / macOS
# .venv\Scripts\activate         # Windows

# Instalar dependências
pip install -r requirements.txt
```

Crie um arquivo `.env` na pasta `backend/` com a string de conexão do PostgreSQL e a chave JWT:

```env
DATABASE_URL=postgresql://usuario:senha@localhost:5432/medconsu
SECRET_KEY=sua_chave_secreta_forte
UPLOAD_DIR=uploads
```

Certifique-se de que as tabelas estejam criadas (incluindo a coluna `foto_url` em `pacientes` e `medicos`) e inicie o servidor escutando em todas as interfaces de rede:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

A documentação interativa da API (Swagger) ficará acessível em `http://localhost:8000/docs`.

---

### 2. Configurar e Rodar o Aplicativo Mobile

```bash
cd mobile/medcon-mobile

# Instalar dependências
npm install
```

Em `services/api.ts`, configure a `baseURL` apontando para o **IP local** do computador onde o Uvicorn está rodando:

```ts
export const api = axios.create({
  baseURL: 'http://SEU_IP_LOCAL:8000/v1',
});
```

Inicie o servidor do Expo:

```bash
npx expo start --clear
```

Escaneie o QR Code exibido no terminal utilizando o aplicativo **Expo Go** no smartphone (ou pressione `a` para abrir no emulador Android).

---

## Principais Endpoints da API (`/v1`)

| Método | Rota | Descrição |
| :--- | :--- | :--- |
| `POST` | `/auth/cadastro/paciente` | Cadastro de novo paciente |
| `POST` | `/auth/cadastro/medico` | Cadastro inicial de novo médico |
| `POST` | `/auth/login` | Login por CPF ou e-mail com retorno de token JWT |
| `POST` | `/auth/push-token` | Registro do token Expo Push do dispositivo |
| `GET` / `PUT` | `/usuarios/me` | Consulta e atualização unificada do perfil autenticado |
| `POST` | `/usuarios/me/foto` | Upload da foto de perfil (`multipart/form-data`) |
| `GET` | `/pacientes/medicos` | Listagem e busca de médicos com status de expediente |
| `GET` / `POST` | `/consultas` | Listagem de consultas e criação de nova solicitação |
| `POST` | `/consultas/{id}/responder` | Aceite ou recusa da solicitação pelo médico |
| `POST` | `/consultas/{id}/concluir` | Conclusão da consulta com diagnóstico e anotações |
| `POST` | `/consultas/{id}/cancelar` | Cancelamento respeitando antecedência mínima de 24h |
| `POST` | `/consultas/{id}/reagendar` | Proposta e resposta de reagendamento |
| `GET` / `POST` | `/documentos` | Listagem e upload de documentos clínicos |
| `GET` | `/prontuario/{id_p}` | Consulta do prontuário mediante consentimento ativo |
| `GET` | `/notificacoes` | Listagem cronológica de notificações do usuário |