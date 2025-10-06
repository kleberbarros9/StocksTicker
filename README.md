<<<<<<< HEAD
# StocksTicker
StocksTicker - App Python + Streamlit que monitora ações da B3 e criptomoedas em USD via Google Finance.  Quando o preço de um ativo cai abaixo do threshold definido, envia alertas automáticos via Telegram  a todos os assinantes cadastrados.
=======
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
venv\Scripts\activate         # Windows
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
📧 Contato: kleber.barros@ufrpe.br  

---

## 📜 Licença
Este projeto está licenciado sob os termos da **MIT License**.  
Consulte o arquivo LICENSE ou acesse: [https://opensource.org/licenses/MIT](https://opensource.org/licenses/MIT)
>>>>>>> 184aba2 (Versão inicial do StocksTicker)
