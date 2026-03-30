import json
import os
import uuid
from datetime import datetime
from config import PAPER_TRADING, PORTFOLIO_FILE
from data.collector import fetch_live_price
from trading.risk_manager import calculate_position_size, check_daily_limit

def load_portfolio():
    """Loads the virtual portfolio from disk."""
    if os.path.exists(PORTFOLIO_FILE):
        with open(PORTFOLIO_FILE, 'r') as f:
            return json.load(f)
    return {
        'mode': 'PAPER',
        'initial_balance': 10000.0,
        'usdt_balance': 10000.0,
        'positions': [],
        'trade_history': [],
        'daily_pnl_pct': 0.0,
        'total_pnl_pct': 0.0,
        'created_at': datetime.now().isoformat(),
        'trades_today': 0
    }

def save_portfolio(portfolio):
    """Saves the virtual portfolio to disk."""
    with open(PORTFOLIO_FILE, 'w') as f:
        json.dump(portfolio, f, indent=4)

def execute_paper_trade(signal_dict: dict, symbol: str):
    """Executes a simulated paper trade."""
    portfolio = load_portfolio()
    
    if check_daily_limit(portfolio):
        print("Daily loss limit reached. Trading halted.")
        return
        
    if signal_dict['signal'] == 'HOLD':
        return
        
    current_price = fetch_live_price(symbol)
    if current_price == 0:
        print(f"Could not fetch live price for {symbol}")
        return
        
    # Calculate position size
    risk_pct = min(signal_dict.get('position_size_pct', 2.0), 2.0)
    position_size_usdt = calculate_position_size(portfolio['usdt_balance'], risk_pct, current_price, signal_dict.get('suggested_stop_loss'))
    
    if position_size_usdt > portfolio['usdt_balance']:
        position_size_usdt = portfolio['usdt_balance']
        
    if position_size_usdt <= 0:
        print("Insufficient balance for trade.")
        return
        
    amount = position_size_usdt / current_price
    
    trade = {
        'trade_id': str(uuid.uuid4()),
        'symbol': symbol,
        'type': signal_dict['signal'],
        'entry_price': current_price,
        'amount': amount,
        'usdt_value': position_size_usdt,
        'stop_loss': signal_dict.get('suggested_stop_loss'),
        'take_profit': signal_dict.get('suggested_take_profit'),
        'timestamp': datetime.now().isoformat(),
        'status': 'OPEN'
    }
    
    portfolio['usdt_balance'] -= position_size_usdt
    portfolio['positions'].append(trade)
    portfolio['trades_today'] += 1
    
    save_portfolio(portfolio)
    print(f"Paper trade executed: {trade['type']} {amount} {symbol} @ {current_price}")

def execute_live_trade(signal_dict: dict, symbol: str):
    """Executes a real trade on Binance."""
    if PAPER_TRADING:
        print("Live trading is disabled. Set PAPER_TRADING = False in config.py")
        return
        
    print(f"Executing LIVE trade for {symbol}: {signal_dict['signal']}")
    # Implementation for real Binance API order execution would go here
    # This requires careful handling of API keys, balances, and order types
    pass
