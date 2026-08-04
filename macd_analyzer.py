# -----------------------------------------------------------------------------
# Asynchronous MACD Crossover Scanner for Binance
#
# Description:
# This script uses Python's asyncio library to perform high-performance,
# concurrent analysis of multiple cryptocurrency symbols from Binance.
# It calculates the MACD indicator and detects bullish/bearish crossovers
# on the most recent completed candle. A Semaphore is used to control
# the rate of API requests to avoid hitting exchange limits.
#
# Author: Davood S.
# Version: 1.0
# -----------------------------------------------------------------------------

import asyncio
import pandas as pd
import ccxt.async_support as ccxt  # Import the async version of ccxt

# --- Configuration ---
TIMEFRAME = '1h'  # Timeframe to analyze (e.g., '5m', '15m', '1h', '4h', '1d')
CONCURRENT_REQUEST_LIMIT = 10  # Max number of parallel requests to the exchange

# List of symbols to scan. Add or remove symbols as needed.
SYMBOLS_TO_SCAN = [
    'BTC/USDT', 'ETH/USDT', 'BNB/USDT', 'SOL/USDT', 'XRP/USDT',
    'DOGE/USDT', 'ADA/USDT', 'AVAX/USDT', 'SHIB/USDT', 'DOT/USDT',
    'LINK/USDT', 'TRX/USDT', 'MATIC/USDT', 'ICP/USDT', 'BCH/USDT',
    'LTC/USDT', 'NEAR/USDT', 'UNI/USDT', 'FIL/USDT', 'ATOM/USDT'
]

def calculate_macd(df: pd.DataFrame, fast=12, slow=26, signal=9) -> pd.DataFrame:
    """Calculates MACD indicators (MACD, Signal, Histogram) for a given DataFrame."""
    df['ema_fast'] = df['close'].ewm(span=fast, adjust=False).mean()
    df['ema_slow'] = df['close'].ewm(span=slow, adjust=False).mean()
    df['macd'] = df['ema_fast'] - df['ema_slow']
    df['signal'] = df['macd'].ewm(span=signal, adjust=False).mean()
    df['histogram'] = df['macd'] - df['signal']
    return df

def detect_macd_cross(df: pd.DataFrame) -> str:
    """
    Detects a MACD crossover on the last completed candle (-2 index).
    Returns 'Bullish Cross', 'Bearish Cross', or 'No Signal'.
    """
    # We check the second to last candle [-2] because the last candle [-1] is still in progress.
    prev_candle = df.iloc[-2]
    before_prev_candle = df.iloc[-3]

    # Bullish Cross: MACD crosses above the Signal line
    if prev_candle['macd'] > prev_candle['signal'] and before_prev_candle['macd'] <= before_prev_candle['signal']:
        return "Bullish Cross"

    # Bearish Cross: MACD crosses below the Signal line
    if prev_candle['macd'] < prev_candle['signal'] and before_prev_candle['macd'] >= before_prev_candle['signal']:
        return "Bearish Cross"

    return "No Signal"

async def analyze_symbol_macd(symbol: str, exchange: ccxt.Exchange, semaphore: asyncio.Semaphore):
    """
    Fetches market data, calculates MACD, and detects signals for a single symbol.
    Uses a semaphore to limit concurrent API calls.
    """
    async with semaphore:
        try:
            print(f"Analyzing {symbol}...")
            # Fetch OHLCV (Open, High, Low, Close, Volume) data
            bars = await exchange.fetch_ohlcv(symbol, timeframe=TIMEFRAME, limit=100)
            df = pd.DataFrame(bars, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])

            # Calculate MACD
            df_macd = calculate_macd(df)

            # Detect Crossover Signal
            signal = detect_macd_cross(df_macd)

            if signal != "No Signal":
                return {'symbol': symbol, 'signal': signal, 'status': 'Signal Found'}
            else:
                return {'symbol': symbol, 'signal': 'None', 'status': 'Scan Complete'}

        except Exception as e:
            return {'symbol': symbol, 'signal': 'Error', 'status': str(e)}

async def main():
    """
    Main function to run the asynchronous scanner.
    """
    print("="*50)
    print("Starting Asynchronous MACD Crossover Scanner for Binance")
    print(f"Timeframe: {TIMEFRAME} | Symbols: {len(SYMBOLS_TO_SCAN)}")
    print("="*50)

    exchange = ccxt.binance()
    semaphore = asyncio.Semaphore(CONCURRENT_REQUEST_LIMIT)
    
    # Create a list of analysis tasks
    tasks = [analyze_symbol_macd(symbol, exchange, semaphore) for symbol in SYMBOLS_TO_SCAN]
    
    # Run all tasks concurrently
    results = await asyncio.gather(*tasks)
    
    # Close the exchange connection
    await exchange.close()

    print("\n--- Scan Results ---")
    signals_found = []
    for res in results:
        if res and res['status'] == 'Signal Found':
            signals_found.append(res)
    
    if signals_found:
        for signal in signals_found:
            color_code = "\033[92m" if "Bullish" in signal['signal'] else "\033[91m"
            print(f"🔥 {signal['symbol']}: {color_code}{signal['signal']}\033[0m")
    else:
        print("No significant MACD crossovers detected in this run.")
        
    print("\nScan finished.")

if __name__ == "__main__":
    asyncio.run(main())