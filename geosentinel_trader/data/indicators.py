import pandas as pd
import pandas_ta as ta

def process_historical_data(df: pd.DataFrame) -> pd.DataFrame:
    """Calculates technical indicators and forward outcome labels."""
    if df.empty:
        return df

    # Calculate Indicators
    df['rsi'] = ta.rsi(df['close'], length=14)
    
    macd = ta.macd(df['close'], fast=12, slow=26, signal=9)
    if macd is not None:
        df = pd.concat([df, macd], axis=1)
        # Rename MACD columns for easier access
        df.rename(columns={
            'MACD_12_26_9': 'macd',
            'MACDh_12_26_9': 'macd_hist',
            'MACDs_12_26_9': 'macd_signal'
        }, inplace=True)
    else:
        df['macd'] = 0
        df['macd_hist'] = 0
        df['macd_signal'] = 0

    bbands = ta.bbands(df['close'], length=20, std=2)
    if bbands is not None:
        df = pd.concat([df, bbands], axis=1)
        df.rename(columns={
            'BBL_20_2.0': 'bb_lower',
            'BBM_20_2.0': 'bb_middle',
            'BBU_20_2.0': 'bb_upper',
            'BBP_20_2.0': 'bb_position'
        }, inplace=True)
    else:
        df['bb_lower'] = 0
        df['bb_middle'] = 0
        df['bb_upper'] = 0
        df['bb_position'] = 0

    df['ema_20'] = ta.ema(df['close'], length=20)
    df['ema_50'] = ta.ema(df['close'], length=50)
    df['ema_trend'] = df['ema_20'] - df['ema_50']
    
    df['atr'] = ta.atr(df['high'], df['low'], df['close'], length=14)
    
    # Volume ratio (current volume / 20-period SMA of volume)
    df['vol_sma_20'] = ta.sma(df['volume'], length=20)
    df['volume_ratio'] = df['volume'] / df['vol_sma_20']

    # Forward Outcome Labeling (Look forward 4 candles)
    df['future_close'] = df['close'].shift(-4)
    df['outcome_pct'] = ((df['future_close'] - df['close']) / df['close']) * 100

    def label_outcome(pct):
        if pd.isna(pct):
            return 'UNKNOWN'
        if pct > 2.0:
            return 'STRONG_UP'
        elif 0.5 <= pct <= 2.0:
            return 'WEAK_UP'
        elif -0.5 < pct < 0.5:
            return 'NEUTRAL'
        elif -2.0 <= pct <= -0.5:
            return 'WEAK_DOWN'
        else:
            return 'STRONG_DOWN'

    df['outcome_label'] = df['outcome_pct'].apply(label_outcome)
    
    # Drop NaN values created by indicators and shifting
    df.dropna(inplace=True)
    return df
