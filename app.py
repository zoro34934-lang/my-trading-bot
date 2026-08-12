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
            if not pd.isna(row['SMA_Long'].iloc[0] if isinstance(row['SMA_Long'], pd.Series) else row['SMA_Long']):
                price = float(row['Close'].iloc[0] if isinstance(row['Close'], pd.Series) else row['Close'])
                signal = int(row['Signal'].iloc[0] if isinstance(row['Signal'], pd.Series) else row['Signal'])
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

if __name__ == '__main__':
    app.run(debug=True)
