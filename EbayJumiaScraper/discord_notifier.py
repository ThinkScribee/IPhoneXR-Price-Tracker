"""
Discord notification system for price alerts
"""
import requests
from datetime import datetime

class DiscordNotifier:
    """Send notifications to Discord webhook"""
    
    def __init__(self, webhook_url):
        """
        Initialize Discord notifier
        
        Args:
            webhook_url: Discord webhook URL from your server
        """
        self.webhook_url = webhook_url
    
    def send_message(self, message, title=None):
        """
        Send a simple text message to Discord
        
        Args:
            message: Message content
            title: Optional title for the message
        """
        data = {
            "content": message if not title else None,
            "embeds": [{
                "title": title,
                "description": message,
                "color": 3447003,
                "timestamp": datetime.utcnow().isoformat()
            }] if title else []
        }
        
        try:
            response = requests.post(self.webhook_url, json=data)
            return response.status_code == 204
        except Exception as e:
            print(f"Failed to send Discord message: {e}")
            return False
    
    def send_price_alert(self, product_title, old_price, new_price, source, link):
        """
        Send a formatted price drop alert
        
        Args:
            product_title: Product name
            old_price: Previous price
            new_price: Current price
            source: Marketplace (JiJi or eBay)
            link: Product URL
        """
        price_change = new_price - old_price
        percentage = (price_change / old_price) * 100
        
        if price_change < 0:
            emoji = ":chart_with_downwards_trend:"
            color = 3066993  # Green
            alert_type = "PRICE DROP"
        else:
            emoji = ":chart_with_upwards_trend:"
            color = 15158332  # Red
            alert_type = "PRICE INCREASE"
        
        embed = {
            "title": f"{emoji} {alert_type} ALERT",
            "description": f"**{product_title}**",
            "color": color,
            "fields": [
                {
                    "name": "Source",
                    "value": source,
                    "inline": True
                },
                {
                    "name": "Old Price",
                    "value": f"${old_price:.2f}",
                    "inline": True
                },
                {
                    "name": "New Price",
                    "value": f"${new_price:.2f}",
                    "inline": True
                },
                {
                    "name": "Change",
                    "value": f"${price_change:.2f} ({percentage:+.1f}%)",
                    "inline": False
                },
                {
                    "name": "Link",
                    "value": f"[View Product]({link})",
                    "inline": False
                }
            ],
            "timestamp": datetime.utcnow().isoformat()
        }
        
        data = {"embeds": [embed]}
        
        try:
            response = requests.post(self.webhook_url, json=data)
            return response.status_code == 204
        except Exception as e:
            print(f"Failed to send price alert: {e}")
            return False
    
    def send_summary(self, total_products, price_changes, avg_price_jiji, avg_price_ebay):
        """
        Send daily summary report
        
        Args:
            total_products: Total number of products tracked
            price_changes: Number of price changes detected
            avg_price_jiji: Average JiJi price
            avg_price_ebay: Average eBay price
        """
        embed = {
            "title": ":bar_chart: Daily Price Tracking Summary",
            "color": 5814783,
            "fields": [
                {
                    "name": "Total Products Tracked",
                    "value": str(total_products),
                    "inline": True
                },
                {
                    "name": "Price Changes Detected",
                    "value": str(price_changes),
                    "inline": True
                },
                {
                    "name": "Average JiJi Price",
                    "value": f"${avg_price_jiji:.2f}" if avg_price_jiji else "N/A",
                    "inline": True
                },
                {
                    "name": "Average eBay Price",
                    "value": f"${avg_price_ebay:.2f}" if avg_price_ebay else "N/A",
                    "inline": True
                },
                {
                    "name": "Price Difference",
                    "value": f"${abs(avg_price_jiji - avg_price_ebay):.2f}" if (avg_price_jiji and avg_price_ebay) else "N/A",
                    "inline": True
                }
            ],
            "timestamp": datetime.utcnow().isoformat()
        }
        
        data = {"embeds": [embed]}
        
        try:
            response = requests.post(self.webhook_url, json=data)
            return response.status_code == 204
        except Exception as e:
            print(f"Failed to send summary: {e}")
            return False
