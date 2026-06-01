import matplotlib.pyplot as plt
import matplotlib.animation as animation
from datetime import datetime


from api import BinanceAPI
from database import DatabaseManager


class LiveChart:

    def __init__(self, symbol="BTCUSDT", interval=5000):

        self.symbol = symbol
        self.interval = interval

        self.api = BinanceAPI()
        self.db = DatabaseManager()

        self.times = []
        self.prices = []

        self.fig, self.ax = plt.subplots()



    # =========================================
    def check_alerts(self, symbol, current_price):

        alerts = self.db.get_alerts()

        for alert in alerts:

            alert_id = alert[0]
            alert_symbol = alert[1]
            target_price = alert[2]
            alert_type = alert[3]

            if alert_symbol != symbol:
                continue

            if alert_type == "ABOVE" and current_price >= target_price:

                print(f"ALERT: {symbol} ABOVE {target_price}")
                self.db.deactivate_alert(alert_id)

            elif alert_type == "BELOW" and current_price <= target_price:

                print(f"ALERT: {symbol} BELOW {target_price}")
                self.db.deactivate_alert(alert_id)


    def fetch_data(self):

        price = self.api.get_price(self.symbol)

        if price is None:
            return

        now = datetime.now().strftime("%H:%M:%S")

        self.times.append(now)
        self.prices.append(price)

        self.check_alerts(self.symbol, price)


        self.db.add_history(self.symbol, price, now)


        if len(self.times) > 20:
            self.times.pop(0)
            self.prices.pop(0)

    # =========================================

    def update(self, frame):

        self.fetch_data()

        self.ax.clear()

        self.ax.plot(self.times, self.prices, marker="o")

        self.ax.set_title(f"{self.symbol} LIVE")
        self.ax.set_xlabel("Czas")
        self.ax.set_ylabel("Cena")

        plt.xticks(rotation=45)

        plt.tight_layout()

    # =========================================

    def start(self):

        ani = animation.FuncAnimation(
            self.fig,
            self.update,
            interval=self.interval
        )

        plt.show()