# MedConsu # MedConsu - Gestão de Consultas e Documentos Médicos

O MedConsu é uma plataforma de gestão de consultas e documentos médicos composta por uma aplicação mobile moderna desenvolvida em React Native (Expo) e uma API de alto desempenho construída com FastAPI (Python), integrada a um banco de dados PostgreSQL (Neon) em nuvem.

## Arquitetura do Sistema

- **Frontend:** React Native, Expo, TypeScript, React Navigation e NativeWind.
- **Backend:** Python, FastAPI.
- **Banco de dados:** PostgreSQL (Neon).
- **Comunicação:** API REST com Axios.
- **Armazenamento:** Integração com serviços de armazenamento de documentos.
- **Autenticação:** Sistema de acesso e cadastro de usuários.

## Funcionalidades

- Cadastro de pacientes.
- Cadastro de médicos.
- Login e navegação por perfil.
- Perfil médico.
- Visualização e gerenciamento de documentos médicos.
- Captura de imagens de documentos utilizando a câmera.
- Integração com API para carregamento de informações.
- Sistema de notificações.
- Interface mobile com navegação intuitiva.

## Tecnologias Utilizadas

### Frontend
- React Native
- Expo
- TypeScript
- React Navigation
- NativeWind / Tailwind CSS
- Axios
- Expo Camera
- Expo Notifications

### Backend
- Python
- FastAPI
- SQLAlchemy
- PostgreSQL
- Neon Database

## Como executar o projeto

### Frontend

Instale as dependências:

```bash
npm install
```

Inicie o Expo:

```bash
npx expo start
```

### Backend

Acesse a pasta do backend:

```bash
cd backend
```

Instale as dependências:

```bash
pip install -r requirements.txt
```

Inicie a API:

```bash
uvicorn main:app --reload
```

## Estrutura do Projeto

```text
MedConsu/
├── backend/
│   ├── main.py
│   ├── requirements.txt
│   └── ...
├── src/
│   ├── components/
│   ├── screens/
│   ├── services/
│   └── ...
├── assets/
├── App.tsx
├── package.json
└── README.md
```

## Observações

- O frontend utiliza o Expo para facilitar o desenvolvimento e testes em dispositivos móveis.
- O backend fornece os endpoints para comunicação entre o aplicativo e o banco de dados.
- As configurações de conexão e credenciais devem ser armazenadas em variáveis de ambiente, não diretamente no código.

## Solução de Problemas

### 1. Problemas de conexão com a API

Verifique se o backend está executando e se o endereço configurado no frontend está correto.

### 2. Problemas de dependências

Execute:

```bash
npm install
```

Caso necessário, confira as versões das dependências compatíveis com seu SDK do Expo.

### 3. Erros de Compilação Nativa (Gradle / Java Version)

Se precisar rodar builds nativas (`npx expo run:android`), certifique-se de que a variável de ambiente `JAVA_HOME` está apontando para o JDK 17 (disponível por padrão na pasta `jbr` da instalação do Android Studio), pois versões mais recentes como Java 21 ou 25 podem causar incompatibilidade com tarefas do CMake/Gradle.