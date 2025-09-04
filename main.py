import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

def generate_synthetic_data(start_date, end_date):
    """Generates synthetic stock price data."""
    dates = pd.date_range(start_date, end_date)
    prices = np.cumsum(np.random.normal(0.001, 0.02, len(dates))) + 100
    volume = np.random.randint(1000, 10000, len(dates))
    data = {'price': prices, 'volume': volume}
    df = pd.DataFrame(data, index=dates)
    return df

def calculate_moving_average(df, window):
    """Calculates the moving average of the price."""
    df['moving_average'] = df['price'].rolling(window=window).mean()
    return df

def generate_trading_signals(df, long_window, short_window):
    """Generates trading signals based on moving average crossover."""
    df = calculate_moving_average(df, long_window)
    df = calculate_moving_average(df, short_window)
    df['signal'] = 0.0
    df['signal'][short_window:] = np.where(df['moving_average'][short_window:] > df['moving_average'][short_window:].shift(1), 1.0, 0.0)
    df['positions'] = df['signal'].diff()
    return df

def backtest_strategy(df, initial_capital=100000):
    """Backtests a simple moving average crossover strategy."""
    positions = pd.DataFrame(index=df.index).fillna(0.0)
    positions['stock'] = 100*df['signal']   # Invest 100 shares when signal is 1
    portfolio = positions.multiply(df['price'], axis=0)
    pos_diff = positions.diff()
    portfolio['holdings'] = (positions.multiply(df['price'], axis=0)).sum(axis=1)
    portfolio['cash'] = initial_capital - (pos_diff.multiply(df['price'], axis=0)).sum(axis=1).cumsum()
    portfolio['total'] = portfolio['cash'] + portfolio['holdings']
    portfolio['returns'] = portfolio['total'].pct_change()
    return portfolio

def analyze_performance(portfolio):
    """Analyzes the performance of the backtested strategy."""
    returns = portfolio['returns']
    sharpe_ratio = np.sqrt(252) * (returns.mean() / returns.std())
    print(f"Sharpe Ratio: {sharpe_ratio:.2f}")
    cumulative_returns = (1 + returns).cumprod()
    print(f"Cumulative Returns: {cumulative_returns[-1]:.2f}")

    # Plotting
    plt.figure(figsize=(12, 6))
    plt.plot(portfolio['total'], label='Portfolio Value')
    plt.title('Backtesting Results')
    plt.xlabel('Date')
    plt.ylabel('Portfolio Value')
    plt.legend()
    plt.grid(True)
    plt.show()

if __name__ == '__main__':
    # Generate synthetic data
    data = generate_synthetic_data('2023-01-01', '2023-12-31')

    # Generate trading signals
    data = generate_trading_signals(data, long_window=50, short_window=20)

    # Backtest the strategy
    portfolio = backtest_strategy(data)

    # Analyze performance
    analyze_performance(portfolio)