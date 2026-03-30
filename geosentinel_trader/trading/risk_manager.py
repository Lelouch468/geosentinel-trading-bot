from config import MAX_RISK_PER_TRADE_PCT, DAILY_LOSS_CIRCUIT_BREAKER_PCT

def calculate_position_size(balance: float, risk_pct: float, entry_price: float, stop_loss: float) -> float:
    """Calculates position size based on risk percentage and stop loss distance."""
    if not stop_loss or stop_loss <= 0 or entry_price <= 0:
        # Fallback to fixed fractional sizing if no stop loss
        return balance * (min(risk_pct, MAX_RISK_PER_TRADE_PCT) / 100.0)
        
    risk_amount = balance * (min(risk_pct, MAX_RISK_PER_TRADE_PCT) / 100.0)
    
    # Calculate percentage distance to stop loss
    stop_loss_pct = abs(entry_price - stop_loss) / entry_price
    
    if stop_loss_pct == 0:
        return 0
        
    # Position size = Risk Amount / Stop Loss %
    position_size_usdt = risk_amount / stop_loss_pct
    
    # Cap at total balance
    return min(position_size_usdt, balance)

def check_daily_limit(portfolio: dict) -> bool:
    """Checks if the daily loss limit has been reached."""
    return portfolio.get('daily_pnl_pct', 0) <= DAILY_LOSS_CIRCUIT_BREAKER_PCT

def get_portfolio_summary(portfolio: dict) -> dict:
    """Returns a clean summary of the portfolio state."""
    total_value = portfolio['usdt_balance']
    for pos in portfolio.get('positions', []):
        total_value += pos.get('usdt_value', 0)
        
    return {
        'total_value': total_value,
        'usdt_balance': portfolio['usdt_balance'],
        'open_positions': len(portfolio.get('positions', [])),
        'daily_pnl_pct': portfolio.get('daily_pnl_pct', 0),
        'total_pnl_pct': portfolio.get('total_pnl_pct', 0)
    }
