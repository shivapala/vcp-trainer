import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import random

st.set_page_config(layout="wide", page_title="VCP & Pivot Trainer")

# --- Header ---
st.title("📈 Volatility Contraction Pattern (VCP) Practice Tool")
st.caption("Identify T1, T2, T3 contractions and find the cheat pivot point before revealing.")

# Stock Universe for VCP Candidates
STOCK_UNIVERSE = [
    "NVDA", "AAPL", "MSFT", "AMZN", "META", 
    "TSLA", "AMD", "NFLX", "PLTR", "INTR", "SMCI", "AVGO"
]

if "current_stock" not in st.session_state:
    st.session_state.current_stock = random.choice(STOCK_UNIVERSE)
    st.session_state.revealed = False

# Sidebar Controls
st.sidebar.header("Controls")
if st.sidebar.button("🎲 Next Random Chart", use_container_width=True):
    st.session_state.current_stock = random.choice(STOCK_UNIVERSE)
    st.session_state.revealed = False

if st.sidebar.button("👁️ Reveal / Hide Answer", use_container_width=True):
    st.session_state.revealed = not st.session_state.revealed

# Fetch Stock Data
ticker_symbol = st.session_state.current_stock
data = yf.download(ticker_symbol, period="1y", interval="1d", progress=False)

if not data.empty:
    if isinstance(data.columns, pd.MultiIndex):
        data = data.xs(ticker_symbol, axis=1, level=1)

    df = data.tail(130).copy() # ~6 months trading days
    
    # Calculate Pivot Level (Highest High in the 20 to 5 days preceding current date)
    recent_high = float(df['High'].iloc[-30:-5].max())
    
    # Create Subplots: Price Candlestick (top) + Volume (bottom)
    fig = make_subplots(
        rows=2, cols=1, 
        shared_xaxes=True, 
        vertical_spacing=0.03, 
        row_heights=[0.75, 0.25]
    )

    # Price Candlesticks
    fig.add_trace(go.Candlestick(
        x=df.index, open=df['Open'], high=df['High'],
        low=df['Low'], close=df['Close'], name="Price"
    ), row=1, col=1)

    # Volume Bars
    colors = ['#26a69a' if c >= o else '#ef5350' for c, o in zip(df['Close'], df['Open'])]
    fig.add_trace(go.Bar(
        x=df.index, y=df['Volume'], name="Volume", marker_color=colors
    ), row=2, col=1)

    # Answer Annotations
    if st.session_state.revealed:
        fig.add_hline(
            y=recent_high, line_dash="dash", line_color="#00E676",
            annotation_text=f"Pivot Line (${recent_high:.2f})", annotation_position="top left",
            row=1, col=1
        )
        st.success(f"**Stock Identifier:** `{ticker_symbol}` | **Pivot Breakout Level:** `${recent_high:.2f}`")
    else:
        st.info("🔍 **Quiz Mode:** Find the contracting swings and locate the volume dry-up near the pivot.")

    fig.update_layout(
        title=f"Chart Reference #{abs(hash(ticker_symbol)) % 10000}" if not st.session_state.revealed else f"Stock: {ticker_symbol}",
        xaxis_rangeslider_visible=False,
        template="plotly_dark",
        height=650,
        margin=dict(l=20, r=20, t=40, b=20)
    )

    st.plotly_chart(fig, use_container_width=True)
