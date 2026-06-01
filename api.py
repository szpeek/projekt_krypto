import requests

class BinanceAPI:

    BASE_URL = "https://api.binance.com/api/v3/ticker/price"

    def get_price(self, symbol):

        try:
            response = requests.get(
                f"{self.BASE_URL}?symbol={symbol}"
            )

            data = response.json()

            return float(data["price"])

        except Exception as e:
            print("Błąd API:", e)
            return None
