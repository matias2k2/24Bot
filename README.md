# 24Bot

Bot de automação de login desenvolvido em Python com **Playwright** e **SeleniumBase**. Faz o login num portal, lê o código OTP enviado por e-mail e preenche-o automaticamente. Inclui um agente que aprende com cada tentativa.

## Funcionalidades

- **Login automático** com credenciais guardadas em `.env`.
- **Aceitação automática de cookies**: o banner é tratado sempre que aparece, sem pesquisa manual.
- **Leitura do OTP por e-mail** via IMAP (Gmail), com ligação única e reutilizada.
- **Preenchimento automático do OTP** na página de verificação.
- **Agente adaptativo** (Thompson Sampling): escolhe o tempo de espera pós-login, classifica o resultado (sucesso, credenciais inválidas, bloqueio, timeout) e guarda o que aprendeu em `agent_memoria.json`.
- **Tentativas com backoff**: pausas crescentes entre tentativas e paragem imediata se as credenciais forem inválidas.
- **Logs e screenshots** (`login_ok.png`, `falhou.png`, `erro.png`) para diagnóstico.

## Estrutura

```
24Bot/
├── src/
│   ├── main.py            # orquestra o fluxo
│   ├── Agent/agente.py    # decisão, avaliação e aprendizagem
│   ├── Login/loginPage.py # página de login e cookies
│   ├── Otp/otpEmail.py    # leitura do OTP por IMAP
│   ├── Otp/otpPage.py     # preenchimento do OTP no site
│   └── Captcha/           # verificação de captcha
├── .env                   # credenciais (não enviar para o GitHub)
└── requirements.txt
```

## Instalação

```bash
git clone https://github.com/<teu-utilizador>/24Bot.git
cd 24Bot
python -m venv venv
venv\Scripts\activate
pip install playwright seleniumbase python-dotenv
playwright install chromium
```

## Configuração

Cria um ficheiro `.env` na raiz:

```
LOGIN_URL=
VFS_USERNAME=
PASSWORD=
CDP_URL=http://localhost:9222
EMAIL_USER=
EMAIL_APP_PASSWORD=
```

Para o Gmail, ativa a verificação em 2 passos e cria uma **palavra-passe de aplicação** (nunca uses a palavra-passe normal). Ativa também o IMAP nas definições do Gmail.

## Utilização

```bash
python src/main.py
```

## Fluxo

1. Liga-se ao e-mail (IMAP) e ao browser (CDP).
2. Regista o handler que aceita os cookies automaticamente.
3. Faz login e aguarda o OTP no e-mail.
4. Preenche o OTP e o agente avalia o resultado.
5. Se falhar, espera e tenta de novo (até `MAX_TENTATIVAS`).

## Aviso

Projeto de estudo. Usa-o apenas em contas tuas e confirma que a automação é permitida pelos termos de uso do site. Nunca publiques o `.env` (adiciona-o ao `.gitignore`).
