
import customtkinter as ctk
from tkinter import messagebox
from datetime import datetime

from api import BinanceAPI
from database import DatabaseManager
from charts import ChartManager
from live_chart import LiveChart
from CTkMessagebox import CTkMessagebox

''' 

       api binance
       sqlite zapisywanie histotii kursów + alerty
       matplotlib biblioteka do rysowania wykresow kursu

       '''

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")



# main


class CryptoApp:

    def __init__(self, root):

        self.root = root

        self.root.title("Crypto Monitor")
        self.root.geometry("700x700")
        self.root.configure(fg_color="#0f172a")

        self.api = BinanceAPI()
        self.db = DatabaseManager()
        self.chart = ChartManager()

        self.title_label = ctk.CTkLabel(
            root,
            text="CRYPTO MONITOR",
            font=("Arial", 30, "bold"),
            text_color="#60a5fa"
        )

        self.title_label.pack(pady=25)

        self.main_frame = ctk.CTkFrame(
            root,
            fg_color="#111827",
            corner_radius=20
        )

        self.main_frame.pack(
            padx=25,
            pady=10,
            fill="both",
            expand=True
        )

        self.symbol_label = ctk.CTkLabel(
            self.main_frame,
            text="Symbol kryptowaluty",
            font=("Arial", 18)
        )

        self.symbol_label.pack(pady=(25, 10))

        self.symbol_entry = ctk.CTkEntry(
            self.main_frame,
            width=250,
            height=40,
            font=("Arial", 16),
            corner_radius=10
        )

        self.symbol_entry.insert(0, "BTCUSDT")

        self.symbol_entry.pack()

        self.price_label = ctk.CTkLabel(
            self.main_frame,
            text="Cena: ---",
            font=("Arial", 28, "bold"),
            text_color="#38bdf8"
        )

        self.price_label.pack(pady=30)

        self.button_frame = ctk.CTkFrame(
            self.main_frame,
            fg_color="transparent"
        )

        self.button_frame.pack(pady=15)

        self.price_button = ctk.CTkButton(
            self.button_frame,
            text="Pobierz kurs",
            command=self.show_price,
            width=180,
            height=45,
            corner_radius=12,
            fg_color="#2563eb",
            hover_color="#1d4ed8",
            font=("Arial", 15, "bold")
        )

        self.price_button.grid(row=0, column=0, padx=10, pady=10)

        self.chart_button = ctk.CTkButton(
            self.button_frame,
            text="Historia",
            command=self.show_chart,
            width=180,
            height=45,
            corner_radius=12,
            fg_color="#0ea5e9",
            hover_color="#0284c7",
            font=("Arial", 15, "bold")
        )

        self.chart_button.grid(row=0, column=1, padx=10, pady=10)

        ####################

        self.live_button = ctk.CTkButton(
            self.button_frame,
            text="LIVE CHART",
            command=self.open_live_chart,
            width=180,
            height=45,
            corner_radius=12,
            fg_color="#1e40af",
            hover_color="#1e3a8a",
            font=("Arial", 15, "bold")
        )

        self.live_button.grid(row=1, column=1, padx=30, pady=10)

        self.alert_title = ctk.CTkLabel(
            self.main_frame,
            text="Alert cenowy",
            font=("Arial", 22, "bold"),
            text_color="#93c5fd"
        )

        self.alert_type_label = ctk.CTkLabel(
            self.main_frame,
            text="Typ alertu",
            font=("Arial", 16)
        )

        self.alert_type_label.pack(pady=(10, 5))

        self.alert_type = ctk.StringVar(value="ABOVE")

        self.alert_type_menu = ctk.CTkOptionMenu(
            self.main_frame,
            values=[
                "ABOVE",
                "BELOW"
            ],
            variable=self.alert_type,
            width=250
        )

        self.alert_type_menu.pack(pady=(0, 15))


        self.alert_title.pack(pady=(30, 15))

        self.alert_entry = ctk.CTkEntry(
            self.main_frame,
            width=250,
            height=40,
            placeholder_text="Podaj cenę alertu",
            font=("Arial", 16)
        )

        self.alert_entry.pack()

        self.alert_button = ctk.CTkButton(
            self.main_frame,
            text="Dodaj alert",
            command=self.add_alert,
            width=220,
            height=45,
            corner_radius=12,
            fg_color="#3b82f6",
            hover_color="#2563eb",
            font=("Arial", 15, "bold")
        )

        self.alert_button.pack(pady=20)

        self.status_label = ctk.CTkLabel(
            self.main_frame,
            text="Status: gotowy",
            font=("Arial", 14),
            text_color="#94a3b8"
        )

        self.status_label.pack(side="bottom", pady=20)

    def show_price(self):

        symbol = self.symbol_entry.get().upper()

        try:

            price = self.api.get_price(symbol)

            if price is None:

                messagebox.showerror(
                    "Błąd",
                    "Nie udało się pobrać kursu"
                )

                return

            self.price_label.configure(
                text=f"{symbol}: {price} USDT"
            )

            current_date = datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            )

            self.db.add_history(
                symbol,
                price,
                current_date
            )

            self.status_label.configure(
                text=f"Ostatnia aktualizacja: {current_date}"
            )

            self.check_alerts(symbol, price)

        except Exception as e:

            messagebox.showerror(
                "Błąd",
                str(e)
            )

    def add_alert(self):

        symbol = self.symbol_entry.get().upper()

        try:

            target_price = float(
                self.alert_entry.get()
            )

            selected_type = self.alert_type.get()

            if selected_type.startswith("ABOVE"):
                alert_type = "ABOVE"
            else:
                alert_type = "BELOW"

            self.db.add_alert(
                symbol,
                target_price,
                alert_type
            )

            messagebox.showinfo(
                "Sukces",
                "Alert został dodany"
            )

        except ValueError:

            messagebox.showerror(
                "Błąd",
                "Podaj poprawną liczbę"
            )

    def check_alerts(self, symbol, current_price):

        alerts = self.db.get_alerts()

        for alert in alerts:

            alert_id = alert[0]
            alert_symbol = alert[1]
            target_price = alert[2]
            alert_type = alert[3]

            if alert_symbol != symbol:
                continue

            #wzrost
            if (
                    alert_type == "ABOVE"
                    and current_price >= target_price
            ):

                CTkMessagebox(
                    title="Alert",
                    message=f"{symbol} osiągnął {target_price}"
                )

                self.db.deactivate_alert(alert_id)

            # spadek
            elif (
                    alert_type == "BELOW"
                    and current_price <= target_price
            ):

                CTkMessagebox(
                    title="Alert spadkowy",
                    message=f"{symbol} spadł poniżej {target_price}"
                )

                self.db.deactivate_alert(alert_id)


    #wykres


    def show_chart(self):

        symbol = self.symbol_entry.get().upper()

        history = self.db.get_history(symbol)

        if len(history) == 0:

            messagebox.showwarning(
                "Brak danych",
                "Brak historii kursów"
            )

            return

        self.chart.show_chart(
            history,
            symbol
        )




    def open_live_chart(self):

        symbol = self.symbol_entry.get().upper()

        chart = LiveChart(
            symbol=symbol,
            interval=3000
        )

        chart.start()



root = ctk.CTk()

app = CryptoApp(root)

root.mainloop()


