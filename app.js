// Stock Trend Analysis Dashboard - Frontend JavaScript

// Global state
let currentData = null;
let comparisonData = null;
let currentTab = 'overview';

// DOM Elements
const elements = {
    // Form elements
    stock1: document.getElementById('stock1'),
    stock2: document.getElementById('stock2'),
    comparisonMode: document.getElementById('comparison-mode'),
    stock2Group: document.getElementById('stock2-group'),
    datePreset: document.getElementById('date-preset'),
    customDates: document.getElementById('custom-dates'),
    startDate: document.getElementById('start-date'),
    endDate: document.getElementById('end-date'),
    dateRangeDisplay: document.getElementById('date-range-display'),
    maShort: document.getElementById('ma-short'),
    maMedium: document.getElementById('ma-medium'),
    maLong: document.getElementById('ma-long'),
    predictionDays: document.getElementById('prediction-days'),
    predictionDaysValue: document.getElementById('prediction-days-value'),
    analyzeBtn: document.getElementById('analyze-btn'),
    
    // Display elements
    loading: document.getElementById('loading'),
    initialState: document.getElementById('initial-state'),
    results: document.getElementById('results'),
    
    // Tab elements
    tabBtns: document.querySelectorAll('.tab-btn'),
    tabContents: document.querySelectorAll('.tab-content'),
    
    // Content containers
    stockHeaders: document.getElementById('stock-headers'),
    metricsContainer: document.getElementById('metrics-container'),
    mainChart: document.getElementById('main-chart'),
    analysisContent: document.getElementById('analysis-content'),
    predictionChart: document.getElementById('prediction-chart'),
    comparisonContent: document.getElementById('comparison-content'),
    rawDataContent: document.getElementById('raw-data-content')
};

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    initializeEventListeners();
    setDefaultDates();
    updateDateRangeDisplay();
});

// Event Listeners
function initializeEventListeners() {
    // Comparison mode toggle
    elements.comparisonMode.addEventListener('change', (e) => {
        elements.stock2Group.style.display = e.target.checked ? 'block' : 'none';
    });
    
    // Date preset change
    elements.datePreset.addEventListener('change', (e) => {
        if (e.target.value === 'Custom') {
            elements.customDates.style.display = 'block';
        } else {
            elements.customDates.style.display = 'none';
            updateDateRangeDisplay();
        }
    });
    
    // Custom date changes
    elements.startDate.addEventListener('change', updateDateRangeDisplay);
    elements.endDate.addEventListener('change', updateDateRangeDisplay);
    
    // Prediction days slider
    elements.predictionDays.addEventListener('input', (e) => {
        elements.predictionDaysValue.textContent = `${e.target.value} days`;
    });
    
    // Analyze button
    elements.analyzeBtn.addEventListener('click', analyzeStock);
    
    // Tab navigation
    elements.tabBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            const tabId = btn.dataset.tab;
            switchTab(tabId);
        });
    });
}

// Set default dates
function setDefaultDates() {
    const endDate = new Date();
    const startDate = new Date();
    startDate.setFullYear(endDate.getFullYear() - 1);
    
    elements.endDate.value = endDate.toISOString().split('T')[0];
    elements.startDate.value = startDate.toISOString().split('T')[0];
}

// Update date range display
function updateDateRangeDisplay() {
    const preset = elements.datePreset.value;
    let startDate, endDate;
    
    if (preset === 'Custom') {
        startDate = new Date(elements.startDate.value);
        endDate = new Date(elements.endDate.value);
    } else {
        endDate = new Date();
        startDate = new Date();
        
        switch(preset) {
            case '1M': startDate.setMonth(endDate.getMonth() - 1); break;
            case '3M': startDate.setMonth(endDate.getMonth() - 3); break;
            case '6M': startDate.setMonth(endDate.getMonth() - 6); break;
            case '1Y': startDate.setFullYear(endDate.getFullYear() - 1); break;
            case '5Y': startDate.setFullYear(endDate.getFullYear() - 5); break;
        }
    }
    
    const formatDate = (date) => date.toLocaleDateString('en-US', { 
        month: 'short', day: 'numeric', year: 'numeric' 
    });
    
    elements.dateRangeDisplay.textContent = `${formatDate(startDate)} - ${formatDate(endDate)}`;
}

// Get date parameters
function getDateParams() {
    const preset = elements.datePreset.value;
    
    if (preset === 'Custom') {
        return {
            start_date: elements.startDate.value,
            end_date: elements.endDate.value
        };
    }
    
    const endDate = new Date();
    const startDate = new Date();
    
    switch(preset) {
        case '1M': startDate.setMonth(endDate.getMonth() - 1); break;
        case '3M': startDate.setMonth(endDate.getMonth() - 3); break;
        case '6M': startDate.setMonth(endDate.getMonth() - 6); break;
        case '1Y': startDate.setFullYear(endDate.getFullYear() - 1); break;
        case '5Y': startDate.setFullYear(endDate.getFullYear() - 5); break;
    }
    
    return {
        start_date: startDate.toISOString().split('T')[0],
        end_date: endDate.toISOString().split('T')[0]
    };
}

// Switch tabs
function switchTab(tabId) {
    currentTab = tabId;
    
    // Update button states
    elements.tabBtns.forEach(btn => {
        btn.classList.toggle('active', btn.dataset.tab === tabId);
    });
    
    // Update content visibility
    elements.tabContents.forEach(content => {
        content.classList.toggle('active', content.id === `${tabId}-tab`);
    });
}

// Main analyze function
async function analyzeStock() {
    const symbol = elements.stock1.value;
    const comparisonMode = elements.comparisonMode.checked;
    const symbol2 = comparisonMode ? elements.stock2.value : null;
    
    const dateParams = getDateParams();
    const maParams = {
        ma_short: elements.maShort.value,
        ma_medium: elements.maMedium.value,
        ma_long: elements.maLong.value
    };
    
    // Show loading
    elements.loading.style.display = 'flex';
    elements.initialState.style.display = 'none';
    
    try {
        // Fetch primary stock data
        const params = new URLSearchParams({
            symbol: symbol,
            ...dateParams,
            ...maParams
        });
        
        const response = await fetch(`/api/stock-data?${params}`);
        
        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.error || `HTTP error! status: ${response.status}`);
        }
        
        currentData = await response.json();
        
        if (currentData.error) {
            throw new Error(currentData.error);
        }
        
        // Fetch comparison data if enabled
        if (comparisonMode && symbol2) {
            const compareParams = new URLSearchParams({
                symbols: `${symbol},${symbol2}`,
                ...dateParams
            });
            
            const compareResponse = await fetch(`/api/compare?${compareParams}`);
            comparisonData = await compareResponse.json();
        } else {
            comparisonData = null;
        }
        
        // Display results
        displayResults();
        
    } catch (error) {
        console.error('Error:', error);
        elements.loading.style.display = 'none';
        elements.initialState.style.display = 'none';
        elements.results.style.display = 'block';
        
        // Show error in the UI
        elements.stockHeaders.innerHTML = `
            <div class="info-alert" style="background-color: rgba(239, 68, 68, 0.1); border-color: rgba(239, 68, 68, 0.3);">
                <h3 style="color: #ef4444; margin-bottom: 0.5rem;">⚠️ Error Loading Data</h3>
                <p>${error.message}</p>
                <p style="margin-top: 0.5rem; font-size: 0.875rem;">Please try a different stock symbol or date range.</p>
            </div>
        `;
        elements.metricsContainer.innerHTML = '';
        elements.mainChart.innerHTML = '';
        elements.analysisContent.innerHTML = '';
        elements.predictionChart.innerHTML = '';
    } finally {
        elements.loading.style.display = 'none';
    }
}

// Display all results
function displayResults() {
    elements.results.style.display = 'block';
    
    displayOverview();
    displayAnalysis();
    
    if (comparisonData) {
        displayComparison();
    }
    
    displayRawData();
}

// Display Overview Tab
function displayOverview() {
    const data = currentData;
    
    // Stock header
    let trendClass = 'trend-neutral';
    if (data.trend.trend === 'UPTREND') trendClass = 'trend-up';
    else if (data.trend.trend === 'DOWNTREND') trendClass = 'trend-down';
    else if (data.trend.trend === 'VOLATILE') trendClass = 'trend-volatile';
    
    elements.stockHeaders.innerHTML = `
        <div class="stock-header">
            <div class="stock-info">
                <h2>${data.company_name}</h2>
                <p>${data.symbol} • ${data.sector}</p>
            </div>
            <div class="trend-indicator ${trendClass}">
                ${data.trend.signal} ${data.trend.trend}
            </div>
        </div>
    `;
    
    // Metrics
    const priceChangeClass = data.price_change >= 0 ? 'positive' : 'negative';
    const volChange = ((data.volume / data.avg_volume) - 1) * 100;
    const volChangeClass = volChange >= 0 ? 'positive' : 'negative';
    
    elements.metricsContainer.innerHTML = `
        <div class="metrics-grid">
            <div class="metric-card">
                <div class="metric-label">Current Price</div>
                <div class="metric-value">$${data.current_price.toFixed(2)}</div>
                <div class="metric-delta ${priceChangeClass}">${data.price_change >= 0 ? '+' : ''}${data.price_change.toFixed(2)}%</div>
            </div>
            <div class="metric-card">
                <div class="metric-label">Volume</div>
                <div class="metric-value">${formatNumber(data.volume)}</div>
                <div class="metric-delta ${volChangeClass}">${volChange >= 0 ? '+' : ''}${volChange.toFixed(1)}% vs avg</div>
            </div>
            <div class="metric-card">
                <div class="metric-label">Volatility (Ann.)</div>
                <div class="metric-value">${data.volatility.toFixed(2)}%</div>
            </div>
            <div class="metric-card">
                <div class="metric-label">P/E Ratio</div>
                <div class="metric-value">${data.pe_ratio ? data.pe_ratio.toFixed(2) : 'N/A'}</div>
            </div>
            <div class="metric-card">
                <div class="metric-label">Market Cap</div>
                <div class="metric-value">${data.market_cap ? formatLargeNumber(data.market_cap) : 'N/A'}</div>
            </div>
        </div>
    `;
    
    // Main chart
    const chartData = data.chart_data;
    const trace1 = {
        x: chartData.dates,
        open: chartData.open,
        high: chartData.high,
        low: chartData.low,
        close: chartData.close,
        type: 'candlestick',
        name: 'OHLC',
        increasing: { line: { color: '#10b981' } },
        decreasing: { line: { color: '#ef4444' } }
    };
    
    const trace2 = {
        x: chartData.dates,
        y: chartData.ma_20,
        type: 'scatter',
        mode: 'lines',
        name: 'MA 20',
        line: { color: '#3b82f6', width: 1 }
    };
    
    const trace3 = {
        x: chartData.dates,
        y: chartData.ma_50,
        type: 'scatter',
        mode: 'lines',
        name: 'MA 50',
        line: { color: '#f59e0b', width: 1 }
    };
    
    const trace4 = {
        x: chartData.dates,
        y: chartData.ma_200,
        type: 'scatter',
        mode: 'lines',
        name: 'MA 200',
        line: { color: '#ef4444', width: 1 }
    };
    
    const layout = {
        title: 'Price Chart with Moving Averages',
        paper_bgcolor: 'transparent',
        plot_bgcolor: 'transparent',
        font: { color: '#94a3b8' },
        xaxis: { 
            gridcolor: '#334155',
            rangeslider: { visible: false }
        },
        yaxis: { gridcolor: '#334155', title: 'Price ($)' },
        legend: { orientation: 'h', y: 1.1 },
        margin: { t: 60 }
    };
    
    Plotly.newPlot('main-chart', [trace1, trace2, trace3, trace4], layout, {responsive: true});
}

// Display Analysis Tab
async function displayAnalysis() {
    const data = currentData;
    const maParams = {
        ma_short: elements.maShort.value,
        ma_medium: elements.maMedium.value,
        ma_long: elements.maLong.value
    };
    const dateParams = getDateParams();
    
    // Fetch predictions
    const predictionParams = new URLSearchParams({
        symbol: data.symbol,
        days: elements.predictionDays.value,
        ...dateParams
    });
    
    try {
        const response = await fetch(`/api/predict?${predictionParams}`);
        const predictionData = await response.json();
        
        // Analysis content
        const stats = data.stats;
        const meanReturnColor = stats.mean_return >= 0 ? 'text-success' : 'text-danger';
        const totalReturnColor = stats.total_return >= 0 ? 'text-success' : 'text-danger';
        const maSignalColor = data.ma_signal.type === 'bullish' ? '#10b981' : 
                             data.ma_signal.type === 'bearish' ? '#ef4444' : '#94a3b8';
        
        elements.analysisContent.innerHTML = `
            <div class="stats-section">
                <h3>Technical Analysis - ${data.symbol}</h3>
                <div class="stats-grid-3">
                    <div>
                        <h4 class="mb-2">Price Statistics</h4>
                        <div class="stat-card">
                            <div class="stat-label">Mean Price</div>
                            <div class="stat-value">$${stats.mean_price.toFixed(2)}</div>
                        </div>
                        <div class="stat-card mt-2">
                            <div class="stat-label">Std Dev</div>
                            <div class="stat-value">$${stats.std_price.toFixed(2)}</div>
                        </div>
                        <div class="stat-card mt-2">
                            <div class="stat-label">Min / Max</div>
                            <div class="stat-value">$${stats.min_price.toFixed(2)} / $${stats.max_price.toFixed(2)}</div>
                        </div>
                    </div>
                    <div>
                        <h4 class="mb-2">Return Statistics</h4>
                        <div class="stat-card">
                            <div class="stat-label">Mean Daily Return</div>
                            <div class="stat-value ${meanReturnColor}">${stats.mean_return.toFixed(3)}%</div>
                        </div>
                        <div class="stat-card mt-2">
                            <div class="stat-label">Volatility</div>
                            <div class="stat-value">${stats.std_return.toFixed(3)}%</div>
                        </div>
                        <div class="stat-card mt-2">
                            <div class="stat-label">Total Return</div>
                            <div class="stat-value ${totalReturnColor}">${stats.total_return.toFixed(2)}%</div>
                        </div>
                    </div>
                    <div>
                        <h4 class="mb-2">Trend Signals</h4>
                        <div class="stat-card">
                            <div class="stat-label">MA Signal</div>
                            <div class="stat-value" style="color: ${maSignalColor}; font-size: 1rem;">
                                ${data.ma_signal.icon} ${data.ma_signal.signal}
                            </div>
                        </div>
                        <div class="stat-card mt-2">
                            <div class="stat-label">Current Trend</div>
                            <div class="stat-value">${data.trend.trend}</div>
                        </div>
                        <div class="stat-card mt-2">
                            <div class="stat-label">Trend Slope</div>
                            <div class="stat-value">${data.trend.slope.toFixed(4)}</div>
                        </div>
                    </div>
                </div>
            </div>
        `;
        
        // Prediction chart
        const chartData = data.chart_data;
        const historicalTrace = {
            x: chartData.dates,
            y: chartData.close,
            type: 'scatter',
            mode: 'lines',
            name: 'Historical',
            line: { color: '#3b82f6', width: 2 }
        };
        
        const predictedTrace = {
            x: predictionData.dates,
            y: predictionData.predicted_prices,
            type: 'scatter',
            mode: 'lines',
            name: 'Predicted',
            line: { color: '#f59e0b', width: 2, dash: 'dash' }
        };
        
        const upperBoundTrace = {
            x: predictionData.dates,
            y: predictionData.upper_bound,
            type: 'scatter',
            mode: 'lines',
            name: 'Upper Bound',
            line: { color: 'rgba(245, 158, 11, 0.3)', width: 1 },
            fill: 'tonexty',
            fillcolor: 'rgba(245, 158, 11, 0.1)'
        };
        
        const lowerBoundTrace = {
            x: predictionData.dates,
            y: predictionData.lower_bound,
            type: 'scatter',
            mode: 'lines',
            name: 'Lower Bound',
            line: { color: 'rgba(245, 158, 11, 0.3)', width: 1 },
            fill: 'tonexty',
            fillcolor: 'rgba(245, 158, 11, 0.1)'
        };
        
        const changeColor = predictionData.price_change_pct >= 0 ? '#10b981' : '#ef4444';
        const changeSign = predictionData.price_change_pct >= 0 ? '+' : '';
        
        const layout = {
            title: `Price Prediction - Expected Change: <span style="color: ${changeColor}">${changeSign}${predictionData.price_change_pct.toFixed(2)}%</span>`,
            paper_bgcolor: 'transparent',
            plot_bgcolor: 'transparent',
            font: { color: '#94a3b8' },
            xaxis: { gridcolor: '#334155', title: 'Date' },
            yaxis: { gridcolor: '#334155', title: 'Price ($)' },
            legend: { orientation: 'h', y: 1.1 },
            margin: { t: 80 }
        };
        
        Plotly.newPlot('prediction-chart', 
            [historicalTrace, lowerBoundTrace, upperBoundTrace, predictedTrace], 
            layout, 
            {responsive: true}
        );
        
    } catch (error) {
        console.error('Error fetching predictions:', error);
    }
}

// Display Comparison Tab
function displayComparison() {
    if (!comparisonData) {
        elements.comparisonContent.innerHTML = `
            <div class="info-alert">
                Enable comparison mode to see side-by-side analysis.
            </div>
        `;
        return;
    }
    
    const data = comparisonData;
    const symbols = Object.keys(data.comparison_data);
    const colors = ['#3b82f6', '#f59e0b', '#10b981', '#ef4444'];
    
    // Normalized price comparison chart
    const traces = symbols.map((symbol, i) => ({
        x: data.comparison_data[symbol].dates,
        y: data.comparison_data[symbol].normalized,
        type: 'scatter',
        mode: 'lines',
        name: symbol,
        line: { color: colors[i % colors.length], width: 2 }
    }));
    
    const layout = {
        title: 'Normalized Price Comparison (Base = 100)',
        paper_bgcolor: 'transparent',
        plot_bgcolor: 'transparent',
        font: { color: '#94a3b8' },
        xaxis: { gridcolor: '#334155', title: 'Date' },
        yaxis: { gridcolor: '#334155', title: 'Normalized Price' },
        legend: { orientation: 'h', y: 1.1 },
        margin: { t: 60 }
    };
    
    const comparisonChartHtml = `
        <div class="comparison-chart">
            <div id="comparison-price-chart"></div>
        </div>
    `;
    
    // Metrics table
    let metricsHtml = `
        <div class="chart-container">
            <h3 class="chart-title">Performance Metrics</h3>
            <div class="data-table-container">
                <table class="data-table">
                    <thead>
                        <tr>
                            <th>Stock</th>
                            <th>Total Return (%)</th>
                            <th>Volatility (%)</th>
                            <th>Sharpe Ratio</th>
                            <th>Max Drawdown (%)</th>
                        </tr>
                    </thead>
                    <tbody>
    `;
    
    for (const [symbol, metrics] of Object.entries(data.metrics)) {
        metricsHtml += `
            <tr>
                <td><strong>${symbol}</strong></td>
                <td class="${metrics.total_return >= 0 ? 'text-success' : 'text-danger'}">${metrics.total_return.toFixed(2)}%</td>
                <td>${metrics.volatility.toFixed(2)}%</td>
                <td>${metrics.sharpe_ratio.toFixed(2)}</td>
                <td class="text-danger">${metrics.max_drawdown.toFixed(2)}%</td>
            </tr>
        `;
    }
    
    metricsHtml += `
                    </tbody>
                </table>
            </div>
        </div>
    `;
    
    // Correlation matrix
    let correlationHtml = `
        <div class="chart-container">
            <h3 class="chart-title">Return Correlation Matrix</h3>
            <div class="correlation-grid">
    `;
    
    for (const [symbol1, correlations] of Object.entries(data.correlation)) {
        for (const [symbol2, value] of Object.entries(correlations)) {
            if (symbol1 !== symbol2) {
                const color = value > 0 ? `rgba(16, 185, 129, ${Math.abs(value)})` : 
                             `rgba(239, 68, 68, ${Math.abs(value)})`;
                correlationHtml += `
                    <div class="stat-card">
                        <div class="stat-label">${symbol1} vs ${symbol2}</div>
                        <div class="stat-value" style="color: ${value >= 0 ? '#10b981' : '#ef4444'}">
                            ${value.toFixed(2)}
                        </div>
                    </div>
                `;
            }
        }
    }
    
    correlationHtml += `
            </div>
        </div>
    `;
    
    elements.comparisonContent.innerHTML = comparisonChartHtml + metricsHtml + correlationHtml;
    
    // Render comparison chart
    Plotly.newPlot('comparison-price-chart', traces, layout, {responsive: true});
}

// Display Raw Data Tab
function displayRawData() {
    const data = currentData;
    const chartData = data.chart_data;
    
    // Create table rows
    let rowsHtml = '';
    for (let i = 0; i < chartData.dates.length; i++) {
        rowsHtml += `
            <tr>
                <td>${chartData.dates[i]}</td>
                <td>$${chartData.open[i].toFixed(2)}</td>
                <td>$${chartData.high[i].toFixed(2)}</td>
                <td>$${chartData.low[i].toFixed(2)}</td>
                <td>$${chartData.close[i].toFixed(2)}</td>
                <td>${formatNumber(chartData.volume[i])}</td>
            </tr>
        `;
    }
    
    elements.rawDataContent.innerHTML = `
        <div class="chart-container">
            <div class="stock-header" style="border-bottom: none;">
                <div class="stock-info">
                    <h3>${data.symbol} Data</h3>
                </div>
            </div>
            <div class="metrics-grid mb-4">
                <div class="stat-card">
                    <div class="stat-label">Total Rows</div>
                    <div class="stat-value">${chartData.dates.length.toLocaleString()}</div>
                </div>
                <div class="stat-card">
                    <div class="stat-label">Columns</div>
                    <div class="stat-value">6</div>
                </div>
                <div class="stat-card">
                    <div class="stat-label">Date Range</div>
                    <div class="stat-value" style="font-size: 0.875rem;">${chartData.dates[0]} to ${chartData.dates[chartData.dates.length - 1]}</div>
                </div>
            </div>
            <div class="data-table-container">
                <table class="data-table">
                    <thead>
                        <tr>
                            <th>Date</th>
                            <th>Open</th>
                            <th>High</th>
                            <th>Low</th>
                            <th>Close</th>
                            <th>Volume</th>
                        </tr>
                    </thead>
                    <tbody>
                        ${rowsHtml}
                    </tbody>
                </table>
            </div>
        </div>
    `;
}

// Utility functions
function formatNumber(num) {
    if (num >= 1e9) return (num / 1e9).toFixed(2) + 'B';
    if (num >= 1e6) return (num / 1e6).toFixed(2) + 'M';
    if (num >= 1e3) return (num / 1e3).toFixed(2) + 'K';
    return num.toString();
}

function formatLargeNumber(num) {
    if (!num) return 'N/A';
    if (num >= 1e12) return '$' + (num / 1e12).toFixed(2) + 'T';
    if (num >= 1e9) return '$' + (num / 1e9).toFixed(2) + 'B';
    if (num >= 1e6) return '$' + (num / 1e6).toFixed(2) + 'M';
    if (num >= 1e3) return '$' + (num / 1e3).toFixed(2) + 'K';
    return '$' + num.toFixed(2);
}
