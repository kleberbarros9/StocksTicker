import os
import re
import json
import time
import datetime as dt
from pathlib import Path
from dataclasses import dataclass, asdict

import streamlit as st
from dotenv import load_dotenv
import yfinance as yf
import requests
from bs4 import BeautifulSoup
from streamlit_autorefresh import st_autorefresh


# =========================
# CONFIGURAÇÕES GERAIS
# =========================
st.set_page_config(
    page_title="📈 StocksTicker – Monitor de Ações, FIIs e Criptos",
    layout="wide",
    page_icon="📊"
)

load_dotenv()

DATA_FILE = Path("watchlist.json")
REFRESH_EVERY_MIN = 5  # minutos
REFRESH_MS = REFRESH_EVERY_MIN * 60 * 1000


# =========================
# ESTRUTURA DOS DADOS
# =========================
@dataclass
class WatchItem:
    ticker: str
    threshold: float
    last_price: float | None = None
    last_check: str | None = None


def load_watchlist():
    """Carrega o JSON com os tickers e thresholds"""
    if DATA_FILE.exists():
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            raw = json.load(f)
        return {k: WatchItem(**v) for k, v in raw.items()}
    return {}


def save_watchlist(items: dict[str, WatchItem]):
    """Salva o JSON atualizado"""
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump({k: asdict(v) for k, v in items.items()}, f, ensure_ascii=False, indent=2)


def parse_user_input(text: str) -> dict[str, float]:
    """
    Lê o texto digitado pelo usuário no formato:
      BBAS3, 21.50
      PETR4, 30
      HGLG11, 155.6
      BTC-USD, 90
    """
    out = {}
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        # separa por vírgula, ponto e vírgula ou espaço simples
        parts = re.split(r"[,;]\s*|\s+", line)
        if len(parts) >= 2:
            tck = parts[0].upper().strip()
            val_str = parts[1].replace("R$", "").replace(",", ".")
            try:
                out[tck] = float(val_str)
            except ValueError:
                pass
    return out


# =========================
# ENVIO DE ALERTAS TELEGRAM
# =========================
import json
from pathlib import Path

SUB_FILE = Path("subscribers.json")

def load_subscribers():
    if SUB_FILE.exists():
        try:
            with open(SUB_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return []
    return []

def send_telegram(message: str):
    token = os.getenv("TELEGRAM_TOKEN")
    if not token:
        st.warning("⚠️ TELEGRAM_TOKEN não configurado.")
        return

    subs = load_subscribers()
    if not subs:
        st.warning("⚠️ Nenhum assinante encontrado em subscribers.json.")
        return

    url = f"https://api.telegram.org/bot{token}/sendMessage"
    headers = {"Content-Type": "application/x-www-form-urlencoded"}

    for chat_id in subs:
        try:
            resp = requests.post(url, data={"chat_id": chat_id, "text": message}, headers=headers, timeout=10)
            if resp.status_code != 200:
                st.error(f"Erro ao enviar para {chat_id}: {resp.status_code} {resp.text}")
            else:
                st.success(f"📩 Enviado para {chat_id}")
        except Exception as e:
            st.error(f"Exceção ao enviar para {chat_id}: {e}")


# =========================
# SCRAPER GOOGLE FINANCE ROBUSTO (BVMF, NYSEARCA, NASDAQ, USD)
# =========================
def get_price_googlefinance(ticker: str) -> tuple[float | None, str]:
    """
    Obtém o preço de uma ação, ETF, índice ou cripto do Google Finance.

    - 🇧🇷 Tickers brasileiros (ex: BBAS3) → BVMF → R$
    - 💰 Criptos e pares em USD (ex: BTC-USD) → mantém USD
    - 🌎 Tickers internacionais (ex: IVV, TFLO, QQQ) → tenta NYSEARCA, NASDAQ, NYSE → U$

    Retorna (preço, moeda)
    """
    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        moeda = "R$"
        response = None

        # 1️⃣ Criptomoedas e pares em USD
        if ticker.endswith("-USD"):
            url = f"https://www.google.com/finance/quote/{ticker}?hl=en"
            moeda = "U$"
            response = requests.get(url, headers=headers, timeout=8)

        # 2️⃣ ETFs, índices e ações americanas
        elif re.match(r"^[A-Z]{2,6}$", ticker):
            # tenta NYSEARCA, NASDAQ, NYSE, AMEX
            moeda = "U$"
            for market in ["NYSEARCA", "NASDAQ", "NYSE", "AMEX"]:
                url = f"https://www.google.com/finance/quote/{ticker}:{market}?hl=en"
                resp = requests.get(url, headers=headers, timeout=8)
                if resp.status_code == 200 and "YMlKec" in resp.text:
                    response = resp
                    break
            if response is None:
                return None, moeda

        # 3️⃣ Ações brasileiras
        else:
            url = f"https://www.google.com/finance/quote/{ticker}:BVMF?hl=en"
            moeda = "R$"
            response = requests.get(url, headers=headers, timeout=8)

        # 4️⃣ Verificação e parsing do preço
        if not response or response.status_code != 200:
            return None, moeda

        soup = BeautifulSoup(response.text, "html.parser")
        price_div = soup.find("div", class_="YMlKec fxKbKc")
        if not price_div:
            return None, moeda

        txt = price_div.text.strip()
        raw = re.search(r"[0-9]+(?:[.,][0-9]{1,4})?", txt)
        if not raw:
            return None, moeda

        val = raw.group(0)
        # Normaliza formatos numéricos (21,58 → 21.58 / 1.234,56 → 1234.56)
        if val.count(",") == 1 and val.count(".") == 0:
            val = val.replace(",", ".")
        elif val.count(".") == 1 and val.count(",") == 1:
            val = val.replace(".", "").replace(",", ".")
        val_float = float(val)

        return val_float, moeda

    except Exception:
        return None, "?"




# =========================
# FALLBACK VIA YAHOO FINANCE
# =========================
def get_price_yfinance(ticker: str) -> tuple[float | None, bool]:
    """Fallback via Yahoo Finance"""
    for t in [ticker, f"{ticker}.SA"]:
        try:
            y = yf.Ticker(t)
            p = y.fast_info.get("last_price")
            if p is not None:
                return float(p), False
        except Exception:
            continue
    return None, False


# =========================
# ATUALIZAÇÃO E ALERTAS (com Moeda e Oportunidade) - CORRIGIDO
# =========================
def update_quotes_and_alert(items: dict[str, WatchItem]):
    rows = []
    for key in list(items.keys()):
        w = items[key]

        # 1️⃣ tenta Google Finance (já retorna a moeda correta)
        price, moeda = get_price_googlefinance(w.ticker)

        # 2️⃣ fallback: yfinance → infere a moeda
        if price is None:
            price, _ = get_price_yfinance(w.ticker)
            # Inferência robusta de moeda no fallback
            if w.ticker.endswith("-USD"):
                moeda = "U$"
            elif re.match(r"^[A-Z]{2,6}(\.[A-Z])?$", w.ticker):
                # Tickers internacionais comuns (IVV, TFLO, QQQ, BRK.B etc.)
                moeda = "U$"
            else:
                moeda = "R$"

        now_str = dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        w.last_price = price
        w.last_check = now_str
        items[w.ticker] = w

        # Verifica se é oportunidade
        if price is not None and price < w.threshold:
            msg = f"🔔 Oportunidade: {w.ticker} está a {price:.2f} {moeda} (abaixo de {w.threshold:.2f} {moeda})"
            send_telegram(msg)
            oportunidade = "✅"
        else:
            oportunidade = "❌"

        rows.append({
            "Ticker": w.ticker,
            "Threshold": w.threshold,
            "Última cotação": price,
            "Moeda": moeda,
            "Oportunidade": oportunidade,
            "Última verificação": now_str
        })

        time.sleep(1)

    save_watchlist(items)
    return rows



# =========================
# INTERFACE STREAMLIT
# =========================
st.title("📊 StocksTicker – Monitor de Ações, FIIs e Criptos (Google Finance + Telegram)")

with st.expander("🧭 Como usar", expanded=True):
    st.markdown("""
    - Informe **Ticker** e **Preço-limite (Threshold)**, um por linha.  
      Exemplo:
      ```
      BBAS3, 21.50
      PETR4, 30
      GARE11, 8.80
      BTC-USD, 100
      ```
    - O app coleta preços do **Google Finance** (forçado em inglês).  
      Caso falhe, usa o **Yahoo Finance** como fallback.  
    - A cada **5 minutos** as cotações são atualizadas automaticamente.  
    - Se o preço < threshold, você recebe um **alerta automático no Telegram**.
    """)

user_text = st.text_area("Tickers e Thresholds", "BBAS3, 21.50\nGGRC11, 9.70\nETC-USD, 17", height=120)
do_save = st.button("💾 Salvar/Atualizar Lista")
do_refresh = st.button("🔄 Atualizar Agora")

# Atualização automática
st_autorefresh(interval=REFRESH_MS, key="data_refresh")

watchlist = load_watchlist()
parsed = parse_user_input(user_text)

if do_save:
    for tck, thr in parsed.items():
        if tck in watchlist:
            watchlist[tck].threshold = thr
        else:
            watchlist[tck] = WatchItem(tck, thr)
    save_watchlist(watchlist)
    st.success("✅ Lista atualizada e salva!")

rows = update_quotes_and_alert(watchlist)
st.dataframe(rows, width="stretch")

with st.expander("📁 Visualizar JSON"):
    st.code(json.dumps({k: asdict(v) for k, v in watchlist.items()}, ensure_ascii=False, indent=2), language="json")

st.caption("⚠️ Respeite os termos de uso do Google Finance e use com moderação (1 requisição por minuto/ticker é suficiente).")
