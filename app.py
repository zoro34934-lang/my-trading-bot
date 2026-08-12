from flask import Flask, jsonify, request
import yfinance as yf
import pandas as pd
import numpy as np

# تعريف متغير التطبيق الرئيسي بالاسم الذي تبحث عنه منصة Vercel
app = Flask(__name__)
application = app

@app.route('/api/run-bot', methods=['POST'])
def run_bot():
    data = request.json or {}
    symbol = data.get('symbol', 'AAPL').upper()
    try:
        short_w = int(data.get('short_window', 20))
        long_w = int(data.get('long_window', 50))
    except:
        short_w, long_w = 20, 50
    
    try:
        df = yf.download(symbol, start="2025-01-01")
        if df.empty:
            return jsonify({'error': 'لم يتم العثور على بيانات لهذا الرمز'}), 400
            
        df['SMA_Short'] = df['Close'].rolling(window=short_w).mean()
        df['SMA_Long'] = df['Close'].rolling(window=long_w).mean()
        
        df['Signal'] = 0
        df.loc[df['SMA_Short'] > df['SMA_Long'], 'Signal'] = 1
        df.loc[df['SMA_Short'] < df['SMA_Long'], 'Signal'] = -1
        
        logs = []
        position = 0
        
        for i in range(len(df)):
            row = df.iloc[i]
            sma_long_val = row['SMA_Long'].iloc[0] if isinstance(row['SMA_Long'], pd.Series) else row['SMA_Long']
            if not pd.isna(sma_long_val):
                price_val = row['Close'].iloc[0] if isinstance(row['Close'], pd.Series) else row['Close']
                signal_val = row['Signal'].iloc[0] if isinstance(row['Signal'], pd.Series) else row['Signal']
                
                price = float(price_val)
                signal = int(signal_val)
                date_str = str(df.index[i].date())
                
                status = "مراقبة السوق"
                if signal == 1 and position != 1:
                    status = "شراء (BUY)"
                    position = 1
                elif signal == -1 and position != -1:
                    status = "بيع/إغلاق (SELL)"
                    position = -1
                    
                logs.append({
                    'date': date_str,
                    'price': round(price, 2),
                    'status': status
                })
                
        return jsonify({'symbol': symbol, 'logs': logs[-20:]})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/')
def home():
    return "Bot API is running!"

if __name__ == '__main__':
    app.run(debug=True)
