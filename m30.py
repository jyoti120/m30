import streamlit as st
import yfinance as yf

# ---------------------- UI Styling ----------------------
st.set_page_config(page_title="Smart Forecasting App", layout="centered")

st.markdown("""
    <style>
        .title {
            font-size: 32px; font-weight: 700; color: #5A2EFE; text-align: center;
            padding: 12px; border-radius: 8px;
        }
        .box {
            background: #EFE9FF; padding: 18px; border-radius: 10px;
            margin-top: 10px; font-size: 16px;
        }
        .success-box {
            background: #E6FFE6; padding: 18px; border-radius: 10px;
            color: #007A2E; font-weight: 600;
        }
    </style>
""", unsafe_allow_html=True)

st.markdown('<div class="title">📈 Smart Stock Forecasting (Only yfinance)</div>', unsafe_allow_html=True)

# ---------------------- Inputs ----------------------
ticker = st.text_input("Enter Stock Symbol", "DABUR.NS")
months = st.number_input("Months to Forecast", min_value=1, max_value=24, value=6)
logic = st.selectbox("Choose Forecast Method", [
    "Simple Average", "Weighted Average", "Exponential Smoothing"
])

# ---------------------- Forecast Functions ----------------------
def simple_avg(data): return [sum(data)/len(data)] * months

def weighted_avg(data):
    weights = list(range(1, len(data) + 1))
    avg = sum(p * w for p, w in zip(data, weights)) / sum(weights)
    return [avg] * months

def exponential_smoothing(data, alpha=0.6):
    smoothed = data[0]
    for v in data[1:]:
        smoothed = alpha * v + (1 - alpha) * smoothed
    return [smoothed] * months

# ---------------------- Action ----------------------
if st.button("Run Forecast"):
    try:
        stock = yf.download(ticker, period="5y", interval="1mo", progress=False)

        if stock.empty:
            st.error("Invalid Stock Symbol or No Data Available")
        else:
            prices = stock["Adj Close"].dropna().tolist()

            if logic == "Simple Average":
                forecast = simple_avg(prices)
            elif logic == "Weighted Average":
                forecast = weighted_avg(prices)
            else:
                forecast = exponential_smoothing(prices)

            forecast = [round(x, 2) for x in forecast]
            full_series = prices + forecast

            # Display data
            st.markdown(f'<div class="box"><b>Last {len(prices)} historical prices:</b> {prices[-12:]}</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="box"><b>Forecast for next {months} months:</b> {forecast}</div>', unsafe_allow_html=True)

            # Chart
            st.subheader("📌 Forecast Chart")
            st.line_chart(full_series)

            # Trend detection
            if forecast[0] > prices[-1]:
                trend = "UP 📈 (Bullish Trend)"
                c = "green"
            elif forecast[0] < prices[-1]:
                trend = "DOWN 📉 (Bearish Trend)"
                c = "red"
            else:
                trend = "FLAT ➖ (Stable Trend)"
                c = "blue"

            st.markdown(
                f'<div class="success-box" style="color:{c}">Trend Prediction: {trend}</div>',
                unsafe_allow_html=True
            )
            st.balloons()

    except:
        st.error("Error loading data. Please try again later.")
