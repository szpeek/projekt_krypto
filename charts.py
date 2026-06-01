import matplotlib.pyplot as plt

class ChartManager:

    def show_chart(self, history_data, symbol):

        dates = []
        prices = []

        for row in history_data:
            dates.append(row[0])
            prices.append(row[1])

        plt.plot(dates, prices)

        plt.title(symbol)
        plt.xlabel("Data")
        plt.ylabel("Cena")

        plt.xticks(rotation=45)

        plt.tight_layout()

        plt.show()