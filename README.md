# 📈 StocksTicker – Monitor de Ações e Criptomoedas (Google Finance + Telegram)

O **StocksTicker** é um aplicativo desenvolvido em **Python + Streamlit** que monitora **ações da B3** e **criptomoedas cotadas em dólar (USD)** utilizando dados do **Google Finance**.  
Quando o preço de um ativo cai abaixo de um limite (threshold) definido, o sistema envia automaticamente um **alerta via Telegram** para todos os assinantes cadastrados.

---

## 🧱 Estrutura do Projeto

```
MonitorAcoes/
│
├── app.py                # Aplicação principal em Streamlit
├── requirements.txt      # Dependências do projeto
├── .env                  # Variáveis de ambiente (TOKEN do Telegram)
├── subscribers.json      # Lista de chat_ids que receberão alertas
├── watchlist.json        # Histórico de ativos e últimas cotações
└── README.md             # Documentação do projeto
```

---

## ⚙️ Instalação e Execução

### 1️⃣ Clonar o repositório
```bash
git clone https://github.com/seuusuario/StocksTicker.git
cd StocksTicker
```

### 2️⃣ Criar e ativar o ambiente virtual
```bash
python -m venv venv
source venv/bin/activate        # Linux/Mac
venv\Scripts\activate           # Windows
```

### 3️⃣ Instalar as dependências
```bash
pip install -r requirements.txt
```

### 4️⃣ Configurar o arquivo `.env`
Crie um arquivo `.env` na raiz do projeto com o seguinte conteúdo:
```
TELEGRAM_TOKEN=SEU_TOKEN_AQUI
```

Se desejar enviar alertas para múltiplos usuários, adicione seus **chat_ids** no arquivo `subscribers.json`:
```json
[0123456789, 1234567890]
```

---

## 🤖 Setup do Bot no Telegram

Para que o **StocksTicker** envie alertas via **Telegram**, é necessário criar e configurar um **bot**.  
Siga os passos abaixo:

1. No Telegram, procure pelo usuário **@BotFather**.  
2. Envie o comando:
   ```
   /newbot
   ```
3. Escolha um **nome** e um **nome de usuário** (que sempre termina com “bot”, ex: `StocksTickerBot`).  
4. O BotFather retornará uma **API key**, algo como:
   ```
   1234567890:ABCdefGHIjklMNOpqrSTUvwxYZ
   ```
   Guarde esse valor — ele será o seu **<API_BOT>** e deve ser colocado no arquivo `.env`:
   ```
   TELEGRAM_TOKEN=<API_BOT>
   ```
5. Para testar, abra o chat com o bot recém-criado no Telegram:
   ```
   @NOME_DO_BOT
   ```
   Agora você já pode conversar com ele.

6. Para obter os **chat_ids** dos usuários que interagiram com o bot, acesse:
   ```
   https://api.telegram.org/bot<API_BOT>/getUpdates
   ```
   O campo `"chat":{"id": ... }` retornará o ID de cada usuário.  
   Esses IDs devem ser adicionados no arquivo `subscribers.json` para receber notificações.

---

## ▶️ Executar o Aplicativo
```bash
streamlit run app.py
```
Acesse em seguida:  
👉 [http://localhost:8501](http://localhost:8501)

---

## 👤 Autor
**Kleber Barros**  
Professor e pesquisador – UFRPE  
📧 Contato: knnob9@gmail.com  

---

## 📜 Licença
Este projeto está licenciado sob os termos da **MIT License**.  
Consulte o arquivo LICENSE ou acesse: [https://opensource.org/licenses/MIT](https://opensource.org/licenses/MIT)
