# iPhone XR Price Comparison Dashboard

An interactive Streamlit dashboard comparing iPhone XR prices between JiJi (Nigeria) and eBay (International).

## Features

### 📊 Key Metrics
- Total listings count
- Average prices by marketplace
- Price difference analysis

### 📈 Price Comparison
- Box plots showing price distribution
- Histograms for price frequency
- Price comparison by storage capacity

### 💰 Arbitrage Opportunities
- Identify profitable price differences
- Calculate potential profit margins
- View best deals on eBay

### 📊 Market Analysis
- Marketplace distribution
- Popular colors analysis
- Detailed price statistics

### 🔍 Data Explorer
- Browse raw data
- Filter by marketplace
- Download data as CSV

## Installation

1. Install required packages:
```bash
pip install -r requirements_dashboard.txt
```

Or install individually:
```bash
pip install streamlit pandas plotly
```

## Running the Dashboard

1. Make sure you're in the `EbayJumiaScraper` directory
2. Ensure `JiJi.json` and `ebay.json` are in the same directory
3. Run the dashboard:

```bash
streamlit run dashboard.py
```

4. Your browser will automatically open to `http://localhost:8501`

## Usage

### Sidebar Filters
- **Storage Capacity**: Filter by 64GB, 128GB, or 256GB
- **Price Range**: Adjust the price slider to focus on specific price ranges
- **Colors**: Select specific iPhone colors

### Tabs
1. **Price Comparison**: Visual comparison of prices between marketplaces
2. **Arbitrage Opportunities**: Find profitable reselling opportunities
3. **Market Analysis**: Deep dive into market statistics
4. **Data Explorer**: Browse and download raw data

## Tips

- Use filters to narrow down specific models you're interested in
- Check the Arbitrage tab for potential business opportunities
- Download filtered data for further analysis
- Profit calculations don't include shipping, customs, or fees

## Troubleshooting

**Dashboard won't start:**
- Make sure Streamlit is installed: `pip install streamlit`
- Check that you're in the correct directory

**No data showing:**
- Verify `JiJi.json` and `ebay.json` exist in the same folder as `dashboard.py`
- Check that JSON files contain valid data

**Errors loading data:**
- Ensure JSON files are properly formatted
- Check file encoding (should be UTF-8)

## Future Enhancements

- Real-time currency conversion (USD to NGN)
- Shipping cost calculator
- Price trend analysis over time
- Email alerts for good deals
- More detailed product specifications

## Data Sources

- **JiJi**: Nigerian local marketplace
- **eBay**: International marketplace

Data is scraped using Scrapy with Playwright integration.
