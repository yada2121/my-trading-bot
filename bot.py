import MetaTrader5 as mt5
import pandas as pd
import time

if not mt5.initialize():
    print("MT5 connection failed")
    quit()

symbol = "XAUUSD"
mt5.symbol_select(symbol, True)

print("Advanced Buy/Sell Price Action Bot is running...")

try:
    while True:
        account_info = mt5.account_info()
        if account_info is not None:
            print("-" * 40)
            print(f"Account Balance: ${account_info.balance:.2f} | Open PnL: ${account_info.profit:.2f}")
            print("-" * 40)

        positions = mt5.positions_get(symbol=symbol)
        if positions is not None and len(positions) > 0:
            print("Position already open. Waiting...")
            time.sleep(10)
            continue

        rates = mt5.copy_rates_from_pos(symbol, mt5.TIMEFRAME_H1, 0, 2)
        if rates is not None and len(rates) == 2:
            df = pd.DataFrame(rates)
            prev_candle = df.iloc[0]
            open_price = prev_candle['open']
            close_price = prev_candle['close']
            
            print(f"Prev Candle -> Open: {open_price} | Close: {close_price}")
            
            if close_price > open_price:
                tick = mt5.symbol_info_tick(symbol)
                ask_price = tick.ask
                stop_loss = ask_price - 5.0
                take_profit = ask_price + 10.0
                
                print(f"Bullish Setup! Sending BUY order | Price: {ask_price}")
                
                request = {
                    "action": mt5.TRADE_ACTION_DEAL,
                    "symbol": symbol,
                    "volume": 0.01,
                    "type": mt5.ORDER_TYPE_BUY,
                    "price": ask_price,
                    "sl": stop_loss,
                    "tp": take_profit,
                    "deviation": 20,
                    "magic": 234567,
                    "comment": "PA Buy Bot",
                    "type_time": mt5.ORDER_TIME_GTC,
                    "type_filling": mt5.ORDER_FILLING_FOK,
                }
                result = mt5.order_send(request)
                if result.retcode == mt5.TRADE_RETCODE_DONE:
                    print("SUCCESS: Buy Order Placed!")
                else:
                    print(f"Buy Failed: {result.comment}")

            elif close_price < open_price:
                tick = mt5.symbol_info_tick(symbol)
                bid_price = tick.bid
                stop_loss = bid_price + 5.0
                take_profit = bid_price - 10.0
                
                print(f"Bearish Setup! Sending SELL order | Price: {bid_price}")
                
                request = {
                    "action": mt5.TRADE_ACTION_DEAL,
                    "symbol": symbol,
                    "volume": 0.01,
                    "type": mt5.ORDER_TYPE_SELL,
                    "price": bid_price,
                    "sl": stop_loss,
                    "tp": take_profit,
                    "deviation": 20,
                    "magic": 234567,
                    "comment": "PA Sell Bot",
                    "type_time": mt5.ORDER_TIME_GTC,
                    "type_filling": mt5.ORDER_FILLING_FOK,
                }
                result = mt5.order_send(request)
                if result.retcode == mt5.TRADE_RETCODE_DONE:
                    print("SUCCESS: Sell Order Placed!")
                else:
                    print(f"Sell Failed: {result.comment}")
                    
        time.sleep(10)

except KeyboardInterrupt:
    print("Bot stopped by user.")

mt5.shutdown()