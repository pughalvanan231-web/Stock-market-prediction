# Stock Trend Analysis Dashboard

A professional, interactive stock analysis dashboard built with Flask, HTML/CSS/JavaScript, and Yahoo Finance API.

## 🚀 New Architecture - No Streamlit!

This application has been completely rebuilt using:
- **Backend**: Flask (Python)
- **Frontend**: Pure HTML5, CSS3, JavaScript
- **Charts**: Plotly.js
- **Data**: Yahoo Finance API

## 📁 Project Structure

```
stock-trend-analysis/
├── app.py                      # Flask backend application
├── analysis.py                 # Technical analysis & predictions
├── data.py                     # Yahoo Finance data fetching
├── utils.py                    # Utility functions
├── requirements.txt            # Python dependencies
├── Readme.md                   # This file
├── static/                     # Static assets
│   ├── style.css              # Complete CSS stylesheet
│   ├── app.js                 # Frontend JavaScript
│   └── templates/             # HTML template components
│       └── components.html
└── templates/                 # Flask Jinja2 templates
    └── index.html             # Main dashboard page
```

## ✨ Features

### 📊 Data Analysis
- Real-time stock data from Yahoo Finance
- Historical data with customizable date ranges
- Support for 15+ major stocks (AAPL, GOOGL, MSFT, TSLA, etc.)
- Multiple timeframes (1M, 3M, 6M, 1Y, 5Y, Custom)

### 📈 Technical Indicators
- Moving Averages (20, 50, 200-day customizable)
- Daily Returns calculation
- RSI (Relative Strength Index)
- Trend detection (Uptrend/Downtrend/Sideways/Volatile)
- Volatility analysis (Annualized)
- Volume analysis

### 🔮 Predictions
- Linear regression-based price predictions
- Confidence intervals
- Expected price change percentage
- Adjustable prediction horizon (5-60 days)

### 🎨 User Interface
- Modern, dark-themed dashboard
- Clean, professional design
- Responsive layout (works on mobile!)
- Tab-based navigation
- Real-time chart updates with Plotly.js
- No page reloads - single-page application feel

### 🔄 Comparison Tools
- Compare two stocks simultaneously
- Normalized price comparison
- Performance metrics table
- Return correlation analysis
- Sharpe Ratio, Max Drawdown calculations

### 📱 Additional Features
- Pure HTML/CSS/JavaScript frontend (no dependencies on Streamlit)
- RESTful API backend
- CSV export capability (coming soon)
- Clean separation of concerns
- Easy to customize and extend

## 🚀 Installation

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 2: Run the Application

```bash
python app.py
```

The application will start on `http://localhost:5000`

### Step 3: Open in Browser

Navigate to `http://localhost:5000` in your web browser.

## 🛠️ API Endpoints

The Flask backend provides the following REST API endpoints:

### GET /api/stocks
Returns list of available stocks.

### GET /api/stock-data
Fetch stock data with technical analysis.
**Parameters:**
- `symbol`: Stock symbol (e.g., AAPL)
- `start_date`: Start date (YYYY-MM-DD)
- `end_date`: End date (YYYY-MM-DD)
- `ma_short`, `ma_medium`, `ma_long`: Moving average periods

### GET /api/predict
Get price predictions.
**Parameters:**
- `symbol`: Stock symbol
- `days`: Prediction horizon (5-60)
- `start_date`, `end_date`: Date range

### GET /api/compare
Compare multiple stocks.
**Parameters:**
- `symbols`: Comma-separated stock symbols
- `start_date`, `end_date`: Date range

## 🎨 Customization

### Changing Colors
Edit `static/style.css` and modify the CSS variables at the top:

```css
:root {
    --primary-color: #2563eb;    /* Change to your brand color */
    --success-color: #10b981;    /* Positive/green */
    --danger-color: #ef4444;     /* Negative/red */
    /* ... etc */
}
```

### Adding New Stocks
Edit `data.py` and add to the `STOCK_SYMBOLS` dictionary:

```python
STOCK_SYMBOLS = {
    'AAPL': 'Apple Inc.',
    'GOOGL': 'Alphabet Inc.',
    # Add your stocks here
    'YOUR_STOCK': 'Your Company Name',
}
```

## 📝 Development

### Frontend Development
The frontend is built with vanilla JavaScript and uses:
- Plotly.js for interactive charts
- No frameworks (React/Vue/Angular) - pure JavaScript for simplicity
- CSS Grid and Flexbox for layout
- CSS Variables for theming

### Backend Development
The Flask backend follows RESTful principles:
- Clear separation of API routes
- JSON responses
- Error handling
- Caching decorators available (can be added to data fetching)

## 🔧 Troubleshooting

### Port Already in Use
If port 5000 is already in use, change it in `app.py`:

```python
app.run(debug=True, host='0.0.0.0', port=5001)  # Change port here
```

### Yahoo Finance API Issues
If you encounter rate limiting from Yahoo Finance:
- Wait a few minutes before making more requests
- The app will display error messages for failed requests

### Static Files Not Loading
Make sure your folder structure is correct:
- CSS should be in `static/style.css`
- JavaScript should be in `static/app.js`
- HTML templates should be in `templates/index.html`

## 📄 License

MIT License - feel free to use this for personal or commercial projects!

## 🙏 Credits

- Data provided by [Yahoo Finance](https://finance.yahoo.com/)
- Charts powered by [Plotly.js](https://plotly.com/javascript/)
- Icons and UI inspiration from modern financial dashboards

## 🤝 Contributing

Contributions are welcome! Feel free to:
- Report bugs
- Suggest features
- Submit pull requests

---

**Happy Trading! 📈**
