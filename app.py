import pandas as pd
import streamlit as st
import yfinance as yf
import plotly.graph_objects as go

st.set_page_config(page_title="Mi cartera", page_icon="📈", layout="wide")
st.title("📈 Mi cartera")

archivo = st.file_uploader("Sube tu cartera.csv", type="csv")
if archivo is None:
    st.info("Sube tu archivo cartera.csv para ver tu panel.")
    st.stop()

cartera = pd.read_csv(archivo)

@st.cache_data(ttl=600)
def precio(ticker):
    datos = yf.Ticker(ticker).history(period="5d")
    return None if datos.empty else float(datos["Close"].iloc[-1])

filas = []
for _, p in cartera.iterrows():
    t = str(p["ticker"]).strip()
    pr = precio(t)
    if pr is None:
        st.warning(f"No encuentro precio para {t}")
        continue
    coste = p["participaciones"] * p["precio_compra"]
    valor = p["participaciones"] * pr
    filas.append({"Valor": t, "Precio": pr, "Valor actual": valor,
                  "Ganancia": valor - coste, "Ganancia %": (valor / coste - 1) * 100})

df = pd.DataFrame(filas).sort_values("Valor actual", ascending=False)
df["Peso %"] = df["Valor actual"] / df["Valor actual"].sum() * 100

total = df["Valor actual"].sum()
gan = df["Ganancia"].sum()
mejor = df.loc[df["Ganancia %"].idxmax()]
peor = df.loc[df["Ganancia %"].idxmin()]

c1, c2, c3, c4 = st.columns(4)
c1.metric("Valor total", f"{total:,.2f}")
c2.metric("Ganancia", f"{gan:+,.2f}", f"{gan / (total - gan) * 100:+.1f}%")
c3.metric("Mejor valor", mejor["Valor"], f"{mejor['Ganancia %']:+.1f}%")
c4.metric("Peor valor", peor["Valor"], f"{peor['Ganancia %']:+.1f}%")

izq, der = st.columns(2)
with izq:
    fig = go.Figure(go.Pie(labels=df["Valor"], values=df["Valor actual"],
                           hole=0.55, textinfo="none"))
    fig.update_layout(title="Reparto de la cartera", height=420)
    st.plotly_chart(fig, use_container_width=True)
with der:
    o = df.sort_values("Ganancia %")
    fig = go.Figure(go.Bar(x=o["Ganancia %"], y=o["Valor"], orientation="h",
                           marker_color=["#2ecc71" if v > 0 else "#e74c3c" for v in o["Ganancia %"]],
                           text=[f"{v:+.1f}%" for v in o["Ganancia %"]], textposition="outside"))
    fig.update_layout(title="Ganancia por valor", height=420)
    st.plotly_chart(fig, use_container_width=True)

st.dataframe(df.round(2), hide_index=True, use_container_width=True)
