# Asynchronous MACD Signal Scanner for Binance

This is a high-performance Python script that uses `asyncio` to efficiently scan multiple cryptocurrencies on the Binance exchange for MACD (Moving Average Convergence Divergence) crossover signals.

The script is designed for speed and efficiency, leveraging asynchronous requests to analyze a list of symbols concurrently without getting blocked by API rate limits. It serves as an excellent technical demonstration of advanced Python concepts applied to financial data analysis.

---

### Features

-   **High-Performance Scanning:** Uses `asyncio` to run analyses for multiple symbols in parallel, making the process significantly faster than sequential scanning.
-   **MACD Analysis:** Accurately calculates the MACD Line, Signal Line, and Histogram.
-   **Crossover Detection:** Automatically identifies Bullish (MACD crosses above Signal) and Bearish (MACD crosses below Signal) signals on the last completed candle.
-   **Safe Rate Limiting:** Implements an `asyncio.Semaphore` to control the number of concurrent requests, preventing API rate limit errors from the exchange.
-   **Clean & Modular:** The code is organized into clear, single-responsibility functions, making it easy to read and extend.
-   **Configurable:** Easily change the target timeframe and the list of symbols to scan by editing the configuration variables at the top of the script.

---

### Technologies Used

-   Python 3.x
-   **CCXT:** A powerful library for interacting with cryptocurrency exchange APIs.
-   **Pandas:** The industry-standard library for data manipulation and analysis in Python.
-   **Asyncio:** Python's native library for writing concurrent code using the async/await syntax.

---

### How to Use

1.  **Clone the repository:**
```bash
git clone https://github.com/YOUR_USERNAME/async-crypto-scanner.git
cd async-crypto-scanner
