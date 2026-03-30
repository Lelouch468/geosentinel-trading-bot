import json
from datetime import datetime
from data.collector import fetch_live_price
from trading.executor import load_portfolio, save_portfolio
from memory.vector_store import save_live_trade

def check_open_positions():
    """Monitors open positions for stop-loss, take-profit, or time-stop."""
    portfolio = load_portfolio()
    positions = portfolio.get('positions', [])
    
    if not positions:
        return
        
    updated_positions = []
    closed_trades = []
    
    for pos in positions:
        symbol = pos['symbol']
        current_price = fetch_live_price(symbol)
        
        if current_price == 0:
            updated_positions.append(pos)
            continue
            
        entry_price = pos['entry_price']
        trade_type = pos['type']
        
        # Calculate PnL
        if trade_type == 'BUY':
            pnl_pct = ((current_price - entry_price) / entry_price) * 100
        else: # SELL
            pnl_pct = ((entry_price - current_price) / entry_price) * 100
            
        close_trade = False
        close_reason = ""
        
        # Check Stop Loss
        if pos.get('stop_loss'):
            if (trade_type == 'BUY' and current_price <= pos['stop_loss']) or \
               (trade_type == 'SELL' and current_price >= pos['stop_loss']):
                close_trade = True
                close_reason = "STOP_LOSS"
                
        # Check Take Profit
        if pos.get('take_profit') and not close_trade:
            if (trade_type == 'BUY' and current_price >= pos['take_profit']) or \
               (trade_type == 'SELL' and current_price <= pos['take_profit']):
                close_trade = True
                close_reason = "TAKE_PROFIT"
                
        # Check Time Stop (48h)
        entry_time = datetime.fromisoformat(pos['timestamp'])
        hours_held = (datetime.now() - entry_time).total_seconds() / 3600
        
        if hours_held >= 48.0 and not close_trade:
            close_trade = True
            close_reason = "TIME_STOP"
            
        if close_trade:
            # Close the trade
            pnl_usdt = pos['usdt_value'] * (pnl_pct / 100.0)
            portfolio['usdt_balance'] += pos['usdt_value'] + pnl_usdt
            
            pos['status'] = 'CLOSED'
            pos['exit_price'] = current_price
            pos['pnl_pct'] = pnl_pct
            pos['pnl_usdt'] = pnl_usdt
            pos['close_reason'] = close_reason
            pos['close_time'] = datetime.now().isoformat()
            
            closed_trades.append(pos)
            
            # Save to memory
            outcome = 'WIN' if pnl_pct > 0 else 'LOSS'
            memory_record = {
                'trade_id': pos['trade_id'],
                'record_type': 'LIVE_TRADE',
                'timestamp': pos['close_time'],
                'symbol': symbol,
                'signal': trade_type,
                'entry_price': entry_price,
                'exit_price': current_price,
                'pnl_pct': pnl_pct,
                'outcome': outcome,
                'hold_duration_hours': hours_held
            }
            save_live_trade(memory_record)
            print(f"Closed trade {pos['trade_id']} ({symbol}): {close_reason}, PnL: {pnl_pct:.2f}%")
        else:
            updated_positions.append(pos)
            
    portfolio['positions'] = updated_positions
    portfolio['trade_history'].extend(closed_trades)
    
    # Update total PnL
    if closed_trades:
        total_pnl = sum([t.get('pnl_usdt', 0) for t in portfolio['trade_history']])
        portfolio['total_pnl_pct'] = (total_pnl / portfolio['initial_balance']) * 100
        
    save_portfolio(portfolio)
