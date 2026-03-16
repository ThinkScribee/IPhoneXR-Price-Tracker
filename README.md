# 🛒 E-Commerce Price Tracker & Arbitrage System

A full-stack automated price tracking system that scrapes iPhone XR listings from multiple marketplaces (JiJi Nigeria & eBay), stores data in MySQL, identifies arbitrage opportunities, and sends real-time Discord notifications for price drops.

![Python](https://img.shields.io/badge/Python-3.11-blue)
![Scrapy](https://img.shields.io/badge/Scrapy-2.14-green)
![MySQL](https://img.shields.io/badge/MySQL-8.0-orange)
![Streamlit](https://img.shields.io/badge/Streamlit-1.31-red)

## 🎯 Key Features

### 🕷️ Web Scraping
- **Multi-platform scraping** using Scrapy + Playwright for dynamic content
- Scrapes JiJi.ng (Nigeria) and eBay.com for iPhone XR listings
- Handles JavaScript-rendered pages with headless browser automation
- Currency conversion (NGN, EUR, GBP, AUD → USD)
- Price validation and filtering ($100-$700 range)

### 💾 Database Management
- **MySQL database** with normalized schema
- Products table with source tracking
- Price history table for trend analysis
- Automatic duplicate detection
- Foreign key relationships for data integrity

### 📊 Interactive Dashboard
- **Streamlit web dashboard** with elegant UI
- Real-time price comparison visualizations
- Arbitrage opportunity calculator
- Market analysis with Plotly charts
- Filterable data explorer (storage, color, price range)
- CSV export functionality

### 🔔 Automated Notifications
- **Discord webhook integration** for instant alerts
- Price drop notifications (configurable threshold)
- Daily summary reports with statistics
- Embedded rich messages with product links

### ☁️ Cloud Deployment
- **GitHub Actions** workflow for automated daily scraping
- **Railway.app** MySQL database hosting
- Environment-based configuration (local/production)
- Scheduled execution (daily at 9 AM UTC)

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    GitHub Actions (Scheduler)                │
│                    Runs Daily @ 9 AM UTC                     │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│                  Scrapy Spiders (Data Collection)            │
│  ┌──────────────┐              ┌──────────────┐            │
│  │ JiJi Spider  │              │ eBay Spider  │            │
│  │ (Playwright) │              │ (Playwright) │            │
│  └──────┬───────┘              └──────┬───────┘            │
└─────────┼──────────────────────────────┼───────────────────┘
          │                              │
          ▼                              ▼
┌─────────────────────────────────────────────────────────────┐
│                    Pipeline Processing                       │
│  • Data Cleaning  • Currency Conversion  • Validation       │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│              MySQL Database (Railway Cloud)                  │
│  ┌──────────────────┐      ┌─────────────────┐            │
│  │  products table  │──────│ price_history   │            │
│  │  - id            │      │ - id            │            │
│  │  - title         │      │ - product_id    │            │
│  │  - link          │      │ - price         │            │
│  │  - price         │      │ - scraped_at    │            │
│  │  - source        │      └─────────────────┘            │
│  └──────────────────┘                                       │
└────────────────────┬────────────────────────────────────────┘
                     │
          ┌──────────┴──────────┐
          ▼                     ▼
┌──────────────────┐   ┌──────────────────┐
│ Discord Notifier │   │ Streamlit        │
│ - Price Alerts   │   │ Dashboard        │
│ - Daily Summary  │   │ - Visualizations │
└──────────────────┘   │ - Arbitrage Calc │
                       └──────────────────┘
```

## 📁 Project Structure

```
EbayJumiaScraper/
├── EbayJumiaScraper/
│   ├── spiders/
│   │   ├── JiJiSpider.py          # JiJi.ng scraper
│   │   ├── ebay_spider.py         # eBay scraper
│   │   └── walmart_spider.py      # Walmart scraper (optional)
│   ├── pipelines.py               # Data processing & MySQL storage
│   ├── settings.py                # Scrapy configuration
│   └── middlewares.py             # Custom middleware
├── dashboard.py                   # Streamlit visualization dashboard
├── automated_tracker.py           # Main automation script
├── discord_notifier.py            # Discord webhook integration
├── db_config.py                   # Database configuration
├── tracker_config.py              # Tracker settings
├── requirements.txt               # Python dependencies
└── .env                          # Environment variables

.github/
└── workflows/
    └── price_tracker.yml          # GitHub Actions workflow
```

## 🚀 Getting Started

### Prerequisites
- Python 3.11+
- MySQL 8.0+
- Discord webhook URL
- Git

### Local Installation

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/price-tracker.git
cd price-tracker
```

2. **Install dependencies**
```bash
pip install -r EbayJumiaScraper/requirements.txt
playwright install chromium
```

3. **Configure MySQL database**
```bash
mysql -u root -p
CREATE DATABASE price_comparison;
```

4. **Update configuration files**

Edit `EbayJumiaScraper/db_config.py`:
```python
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'your_password',
    'database': 'price_comparison',
    'port': 3306
}
```

Edit `EbayJumiaScraper/tracker_config.py`:
```python
DISCORD_WEBHOOK_URL = "your_discord_webhook_url"
PRICE_DROP_THRESHOLD = 10.0
```

5. **Run scrapers manually**
```bash
cd EbayJumiaScraper
scrapy crawl JiJiSpider
scrapy crawl ebay_spider
```

6. **Launch dashboard**
```bash
streamlit run EbayJumiaScraper/dashboard.py
```

## ☁️ Cloud Deployment Guide

### Step 1: Deploy MySQL Database on Railway

1. Go to [Railway.app](https://railway.app) and create account
2. Create new project → Add MySQL database
3. Copy connection details:
   - `MYSQLHOST`
   - `MYSQLPORT`
   - `MYSQLUSER`
   - `MYSQLPASSWORD`
   - `MYSQLDATABASE`

### Step 2: Configure GitHub Secrets

1. Go to your GitHub repository
2. Settings → Secrets and variables → Actions
3. Add the following secrets:
   - `RAILWAY_HOST`
   - `RAILWAY_PORT`
   - `RAILWAY_USER`
   - `RAILWAY_PASSWORD`
   - `RAILWAY_DATABASE`
   - `DISCORD_WEBHOOK_URL`

### Step 3: Enable GitHub Actions

The workflow is already configured in `.github/workflows/price_tracker.yml`

It will automatically:
- Run daily at 9 AM UTC
- Install dependencies
- Execute both scrapers
- Store data in Railway MySQL
- Send Discord notifications

### Step 4: Manual Trigger (Optional)

Go to Actions tab → Automated Price Tracker → Run workflow

## 📊 Dashboard Features

Access the dashboard at `http://localhost:8501` after running:
```bash
streamlit run EbayJumiaScraper/dashboard.py
```

### Tabs:
1. **Price Comparison** - Box plots, histograms, storage-based analysis
2. **Arbitrage Opportunities** - Profit calculations, best deals
3. **Market Analysis** - Distribution charts, color trends, statistics
4. **Data Explorer** - Filterable table, CSV export

### Filters:
- Storage capacity (64GB, 128GB, 256GB)
- Price range slider
- Color selection
- Marketplace filter

## 🔧 Configuration Options

### `tracker_config.py`
```python
DISCORD_WEBHOOK_URL = "your_webhook"      # Discord notifications
PRICE_DROP_THRESHOLD = 10.0               # Alert threshold (USD)
SCRAPER_TIMEOUT = 600                     # Max scraper runtime (seconds)
SCRAPER_DELAY = 5                         # Delay between scrapers
```

### `db_config.py`
Automatically switches between local and production based on `RAILWAY_ENVIRONMENT` variable.

## 📈 Database Schema

### Products Table
```sql
CREATE TABLE products (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(500) NOT NULL,
    link TEXT NOT NULL,
    price DECIMAL(10,2) NOT NULL,
    source VARCHAR(50) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE KEY unique_link (link(255))
);
```

### Price History Table
```sql
CREATE TABLE price_history (
    id INT AUTO_INCREMENT PRIMARY KEY,
    product_id INT NOT NULL,
    price DECIMAL(10,2) NOT NULL,
    scraped_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
);
```

## 🔔 Discord Notifications

### Alert Types:
1. **Price Drop Alert** - When price drops ≥ threshold
2. **Daily Summary** - Total products, price changes, averages
3. **Error Alerts** - Scraper failures

### Example Alert:
```
🚨 PRICE DROP ALERT!
iPhone XR 128GB Black
Old Price: $250.00
New Price: $230.00
💰 You save: $20.00
Source: eBay
[View Product]
```

## 🛠️ Technologies Used

- **Python 3.11** - Core language
- **Scrapy 2.14** - Web scraping framework
- **Playwright** - Headless browser automation
- **MySQL 8.0** - Relational database
- **Streamlit** - Dashboard framework
- **Plotly** - Interactive visualizations
- **Pandas** - Data manipulation
- **GitHub Actions** - CI/CD automation
- **Railway.app** - Cloud database hosting
- **Discord Webhooks** - Real-time notifications

## 📝 Usage Examples

### Run automated tracker locally:
```bash
cd EbayJumiaScraper
python automated_tracker.py
```

### Run specific spider:
```bash
scrapy crawl JiJiSpider -o output.json
```

### Send test Discord notification:
```bash
python send_discord_summary.py
```

## 🤝 Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Open Pull Request

## 📄 License

This project is licensed under the MIT License.

## 🙏 Acknowledgments

- Scrapy documentation
- Playwright team
- Streamlit community
- Railway.app for free database hosting

## 📧 Contact

Your Name - [@yourtwitter](https://twitter.com/yourtwitter)

Project Link: [https://github.com/yourusername/price-tracker](https://github.com/yourusername/price-tracker)

---

⭐ Star this repo if you find it helpful!
