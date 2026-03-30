import pandas as pd
from data.indicators import process_historical_data
from ai.gemini_engine import generate_signal

def run_backtest(df: pd.DataFrame, initial_balance: float = 10000.0) -> dict:
    """Runs a backtest simulation on historical data."""
    if df.empty:
        return {'error': 'Empty dataframe'}
        
    processed_df = process_historical_data(df)
    balance = initial_balance
    positions = []
    trade_history = []
    
    # Simplified backtest loop
    for index, row in processed_df.iterrows():
        # In a real backtest, we'd simulate the full signal generation process
        # Here we use the pre-calculated outcome_label as a proxy for a perfect AI
        # to demonstrate the engine structure
        
        signal = 'HOLD'
        if row['outcome_label'] == 'STRONG_UP':
            signal = 'BUY'
        elif row['outcome_label'] == 'STRONG_DOWN':
            signal = 'SELL'
            
        if signal == 'BUY' and balance > 0:
            # Simulate Buy
            amount = (balance * 0.02) / row['close'] # 2% risk
            cost = amount * row['close']
            balance -= cost
            positions.append({
                'entry_price': row['close'],
                'amount': amount,
                'type': 'BUY'
            })
            
        elif signal == 'SELL' and positions:
            # Simulate Sell (close all positions for simplicity)
            for pos in positions:
                revenue = pos['amount'] * row['close']
                pnl = revenue - (pos['amount'] * pos['entry_price'])
                balance += revenue
                trade_history.append({
                    'entry_price': pos['entry_price'],
                    'exit_price': row['close'],
                    'pnl': pnl,
                    'type': pos['type']
                })
            positions = []
            
    # Close remaining positions at the end
    final_price = processed_df.iloc[-1]['close']
    for pos in positions:
        revenue = pos['amount'] * final_price
        pnl = revenue - (pos['amount'] * pos['entry_price'])
        balance += revenue
        trade_history.append({
            'entry_price': pos['entry_price'],
            'exit_price': final_price,
            'pnl': pnl,
            'type': pos['type']
        })
        
    total_pnl = balance - initial_balance
    win_rate = len([t for t in trade_history if t['pnl'] > 0]) / len(trade_history) if trade_history else 0
    
    return {
        'initial_balance': initial_balance,
        'final_balance': balance,
        'total_pnl': total_pnl,
        'total_pnl_pct': (total_pnl / initial_balance) * 100,
        'total_trades': len(trade_history),
        'win_rate': win_rate * 100,
        'trade_history': trade_history
    }
