"""
forecasting.py - Demand forecasting with Prophet and LSTM.

This was the trickiest part of the project. The LSTM took a lot of 
parameter tuning to get right. The hybrid approach (averaging Prophet 
and LSTM predictions) actually worked better than either alone.
"""

import pandas as pd
import numpy as np
from sklearn.preprocessing import MinMaxScaler
from sklearn.metrics import mean_absolute_error, mean_squared_error
import warnings
warnings.filterwarnings('ignore')


# ---- Prophet Model ----

def train_prophet(train_df, yearly=True, weekly=True, daily=False):
    """
    Trains a Facebook Prophet model for time series forecasting.
    
    Prophet works well out of the box for daily retail data because
    it handles seasonality and holidays automatically.
    
    Parameters:
        train_df: DataFrame with 'ds' and 'y' columns
        yearly/weekly/daily: Seasonality toggles
    
    Returns:
        Fitted Prophet model
    """
    from prophet import Prophet
    
    model = Prophet(
        yearly_seasonality=yearly,
        weekly_seasonality=weekly,
        daily_seasonality=daily,
        changepoint_prior_scale=0.05,  # controls flexibility of trend
        seasonality_prior_scale=10.0,
    )
    
    # add monthly seasonality — retailers often have monthly patterns
    model.add_seasonality(name='monthly', period=30.5, fourier_order=5)
    
    model.fit(train_df[['ds', 'y']])
    print("  Prophet model trained successfully")
    
    return model


def predict_prophet(model, periods=30):
    """Makes future predictions with Prophet."""
    future = model.make_future_dataframe(periods=periods)
    forecast = model.predict(future)
    return forecast


# ---- LSTM Model ----

def create_sequences(data, seq_length=30):
    """
    Creates input sequences for the LSTM model.
    
    Each sequence is 30 days of data, and we predict the next day.
    Tried different lengths (7, 14, 30, 60) — 30 was the sweet spot.
    """
    X, y = [], []
    for i in range(len(data) - seq_length):
        X.append(data[i:i + seq_length])
        y.append(data[i + seq_length])
    return np.array(X), np.array(y)


def train_lstm(train_data, seq_length=30, epochs=50, lr=0.001):
    """
    Trains a simple LSTM model for time series forecasting.
    
    Architecture:
    - 2 LSTM layers (64 and 32 units)
    - Dropout for regularization
    - Dense output layer
    
    I kept it simple on purpose — a bigger model would overfit on 
    our dataset size. The key insight is that LSTM captures patterns 
    that Prophet misses (like complex non-linear trends).
    """
    try:
        import torch
        import torch.nn as nn
        from torch.utils.data import DataLoader, TensorDataset
    except ImportError:
        print("  PyTorch not installed. Skipping LSTM training.")
        print("  Install with: pip install torch")
        return None, None, None
    
    # normalize the data
    scaler = MinMaxScaler()
    scaled = scaler.fit_transform(train_data.reshape(-1, 1)).flatten()
    
    # create sequences
    X, y = create_sequences(scaled, seq_length)
    X = torch.FloatTensor(X).unsqueeze(-1)  # add feature dimension
    y = torch.FloatTensor(y)
    
    dataset = TensorDataset(X, y)
    loader = DataLoader(dataset, batch_size=32, shuffle=True)
    
    # define the model
    class LSTMModel(nn.Module):
        def __init__(self):
            super().__init__()
            self.lstm1 = nn.LSTM(input_size=1, hidden_size=64, batch_first=True)
            self.dropout1 = nn.Dropout(0.2)
            self.lstm2 = nn.LSTM(input_size=64, hidden_size=32, batch_first=True)
            self.dropout2 = nn.Dropout(0.2)
            self.fc = nn.Linear(32, 1)
        
        def forward(self, x):
            out, _ = self.lstm1(x)
            out = self.dropout1(out)
            out, _ = self.lstm2(out)
            out = self.dropout2(out)
            out = self.fc(out[:, -1, :])  # take the last time step
            return out.squeeze()
    
    model = LSTMModel()
    optimizer = torch.optim.Adam(model.parameters(), lr=lr)
    criterion = nn.MSELoss()
    
    # training loop
    model.train()
    losses = []
    for epoch in range(epochs):
        epoch_loss = 0
        for batch_X, batch_y in loader:
            optimizer.zero_grad()
            pred = model(batch_X)
            loss = criterion(pred, batch_y)
            loss.backward()
            optimizer.step()
            epoch_loss += loss.item()
        
        avg_loss = epoch_loss / len(loader)
        losses.append(avg_loss)
        
        if (epoch + 1) % 10 == 0:
            print(f"    Epoch {epoch+1}/{epochs}, Loss: {avg_loss:.6f}")
    
    print(f"  LSTM training complete. Final loss: {losses[-1]:.6f}")
    
    return model, scaler, losses


def predict_lstm(model, scaler, last_sequence, n_future=30, seq_length=30):
    """
    Makes future predictions with the LSTM model.
    
    Uses autoregressive approach — each prediction feeds back 
    as input for the next prediction.
    """
    import torch
    
    model.eval()
    predictions = []
    
    # normalize the input sequence
    current_seq = scaler.transform(last_sequence.reshape(-1, 1)).flatten()
    
    with torch.no_grad():
        for _ in range(n_future):
            x = torch.FloatTensor(current_seq[-seq_length:]).unsqueeze(0).unsqueeze(-1)
            pred = model(x).item()
            predictions.append(pred)
            current_seq = np.append(current_seq, pred)
    
    # inverse transform to get actual values
    predictions = scaler.inverse_transform(
        np.array(predictions).reshape(-1, 1)
    ).flatten()
    
    return predictions


# ---- Hybrid Ensemble ----

def hybrid_forecast(prophet_preds, lstm_preds, weights=(0.6, 0.4)):
    """
    Combines Prophet and LSTM predictions using weighted average.
    
    After testing different weight combos, 60/40 (Prophet/LSTM) worked best.
    Prophet handles seasonality well, LSTM captures residual patterns.
    """
    w_prophet, w_lstm = weights
    
    # make sure arrays are same length
    min_len = min(len(prophet_preds), len(lstm_preds))
    prophet_preds = prophet_preds[:min_len]
    lstm_preds = lstm_preds[:min_len]
    
    hybrid = w_prophet * prophet_preds + w_lstm * lstm_preds
    
    return hybrid


# ---- Evaluation Metrics ----

def compute_mape(actual, predicted):
    """Mean Absolute Percentage Error — the key metric for forecasting"""
    actual = np.array(actual)
    predicted = np.array(predicted)
    
    # avoid division by zero
    mask = actual != 0
    mape = np.mean(np.abs((actual[mask] - predicted[mask]) / actual[mask])) * 100
    
    return mape


def compute_forecast_metrics(actual, predicted):
    """Computes all relevant forecasting metrics at once."""
    metrics = {
        'MAE': mean_absolute_error(actual, predicted),
        'RMSE': np.sqrt(mean_squared_error(actual, predicted)),
        'MAPE': compute_mape(actual, predicted),
    }
    return metrics


def print_forecast_metrics(actual, predicted, model_name="Model"):
    """Pretty-prints forecast evaluation metrics."""
    metrics = compute_forecast_metrics(actual, predicted)
    print(f"\n  {model_name} Performance:")
    print(f"    MAE:  {metrics['MAE']:.2f}")
    print(f"    RMSE: {metrics['RMSE']:.2f}")
    print(f"    MAPE: {metrics['MAPE']:.2f}%")
    return metrics
