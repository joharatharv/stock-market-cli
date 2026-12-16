"""
Phase 4 - Stock Market Management System CLI
script.py
"""

import pymysql
import pymysql.cursors
from tabulate import tabulate
from datetime import datetime

# Database configuration
DB_CONFIG = {
    "host": "localhost",
    "user": "amey",  # Replace with your MySQL username
    "password": "team3",  # Replace with your MySQL password
    "database": "StockMarket",
}

# Utility function for input
def get_input(prompt, data_type=str, condition=lambda x: True, error_msg="Invalid input."):
    while True:
        try:
            user_input = input(prompt + ": ").strip()
            if user_input == '':
                print("Input cannot be empty. Please try again.")
                continue
            value = data_type(user_input)
            if not condition(value):
                print(error_msg)
                continue
            return value
        except ValueError:
            print(f"Invalid input. Expected {data_type.__name__}. Try again.")

def get_date_input(prompt):
    while True:
        date_str = input(prompt + " (YYYY-MM-DD): ").strip()
        try:
            date = datetime.strptime(date_str, '%Y-%m-%d')
            return date
        except ValueError:
            print("Invalid date format. Please enter in YYYY-MM-DD format.")

# Database connection
def connect_to_database():
    try:
        connection = pymysql.connect(
            host=DB_CONFIG["host"],
            user=DB_CONFIG["user"],
            password=DB_CONFIG["password"],
            database=DB_CONFIG["database"],
            cursorclass=pymysql.cursors.DictCursor,
        )
        print("Connected to the database.")
        return connection
    except Exception as e:
        print(f"Database connection failed: {e}")
        exit(1)

# Query Execution Helper
def execute_query(cursor, query, params=None, fetch=False):
    try:
        cursor.execute(query, params)
        if fetch:
            return cursor.fetchall()
    except Exception as e:
        print(f"Query execution error: {e}")
        return None

# Retrieval Commands (5 types)
def retrieve_data(cursor):
    def stocks_by_volume():
        threshold = get_input("Enter minimum trading volume", int, condition=lambda x: x >= 0, error_msg="Volume must be non-negative.")
        results = execute_query(
            cursor,
            "SELECT stock_id, price, volume FROM stock WHERE volume > %s",
            (threshold,),
            fetch=True,
        )
        if results:
            print(tabulate(results, headers="keys", tablefmt="fancy_grid"))
        else:
            print("No stocks found with trading volume above the specified threshold.")

    def brokers_by_commission():
        min_rate = get_input("Enter minimum commission rate", float, condition=lambda x: x >= 0, error_msg="Commission rate must be non-negative.")
        results = execute_query(
            cursor,
            "SELECT name, commission_rate FROM broker WHERE commission_rate > %s",
            (min_rate,),
            fetch=True,
        )
        if results:
            print(tabulate(results, headers="keys", tablefmt="fancy_grid"))
        else:
            print("No brokers found with commission rate above the specified value.")

    def top_stocks_by_sector():
        sector = get_input("Enter sector")
        results = execute_query(
            cursor,
            """
            SELECT name, market_cap FROM company
            WHERE sector = %s
            ORDER BY market_cap DESC
            LIMIT 5
            """,
            (sector,),
            fetch=True,
        )
        if results:
            print(tabulate(results, headers="keys", tablefmt="fancy_grid"))
        else:
            print(f"No companies found in the sector '{sector}'.")

    def portfolio_average_value():
        results = execute_query(
            cursor,
            """
            SELECT investor_id, AVG(value) AS avg_portfolio_value
            FROM portfolio
            GROUP BY investor_id
            """,
            fetch=True,
        )
        if results:
            print(tabulate(results, headers="keys", tablefmt="fancy_grid"))
        else:
            print("No portfolio data available.")

    def companies_by_name_search():
        search_term = get_input("Enter substring to search in company names")
        results = execute_query(
            cursor,
            "SELECT name FROM company WHERE name LIKE %s",
            (f"%{search_term}%",),
            fetch=True,
        )
        if results:
            print(tabulate(results, headers="keys", tablefmt="fancy_grid"))
        else:
            print("No companies found matching the search criteria.")

    options = {
        "1": ("Stocks with high trading volume", stocks_by_volume),
        "2": ("Brokers with high commission", brokers_by_commission),
        "3": ("Top stocks by sector", top_stocks_by_sector),
        "4": ("Average portfolio value by investor", portfolio_average_value),
        "5": ("Search companies by name", companies_by_name_search),
    }

    for key, (desc, _) in options.items():
        print(f"{key}. {desc}")
    choice = get_input("Choose an option", str, condition=lambda x: x in options, error_msg="Invalid choice.")
    options[choice][1]()

# Update Commands (3 types)
def update_data(cursor, connection):
    def update_stock_price_volume():
        stock_id = get_input("Enter stock ID", int, condition=lambda x: x > 0, error_msg="Stock ID must be positive.")
        new_price = get_input("Enter new stock price", float, condition=lambda x: x >= 0, error_msg="Price must be non-negative.")
        new_volume = get_input("Enter new trading volume", int, condition=lambda x: x >= 0, error_msg="Volume must be non-negative.")
        try:
            execute_query(
                cursor,
                "SELECT price, volume FROM stock WHERE stock_id = %s",
                (stock_id,),
            )   
            temp = cursor.fetchone()
            price, volume = temp["price"], temp["volume"]
            execute_query(
                cursor,
                "INSERT INTO price_per_vols VALUES (%s,%s, %s)",
                (new_price, new_volume, new_price / new_volume),
            )
            execute_query(
                cursor,
                "UPDATE stock SET price = %s, volume = %s WHERE stock_id = %s",
                (new_price, new_volume, stock_id),
            )
            execute_query(
                cursor,
                "DELETE FROM price_per_vols WHERE price = %s AND volume = %s",
                (price, volume),
            )
            connection.commit()
            print("Stock price and volume updated.")
        except Exception as e:
            connection.rollback()
            print(f"Failed to update stock price: {e}")

    def update_broker_commission():
        broker_id = get_input("Enter broker ID", int, condition=lambda x: x > 0, error_msg="Broker ID must be positive.")
        new_rate = get_input("Enter new commission rate", float, condition=lambda x: x >= 0, error_msg="Commission rate must be non-negative.")
        try:
            execute_query(
                cursor,
                "UPDATE broker SET commission_rate = %s WHERE broker_id = %s",
                (new_rate, broker_id),
            )
            connection.commit()
            print("Broker commission updated.")
        except Exception as e:
            connection.rollback()
            print(f"Failed to update broker commission: {e}")

    def update_portfolio_value():
        portfolio_id = get_input("Enter portfolio ID", int, condition=lambda x: x > 0, error_msg="Portfolio ID must be positive.")
        new_value = get_input("Enter new portfolio value", float, condition=lambda x: x >= 0, error_msg="Portfolio value must be non-negative.")
        try:
            execute_query(
                cursor,
                "UPDATE portfolio SET value = %s WHERE portfolio_id = %s",
                (new_value, portfolio_id),
            )
            connection.commit()
            print("Portfolio value updated.")
        except Exception as e:
            connection.rollback()
            print(f"Failed to update portfolio value: {e}")

    options = {
        "1": ("Update stock price and volume", update_stock_price_volume),
        "2": ("Update broker commission", update_broker_commission),
        "3": ("Update portfolio value", update_portfolio_value),
    }

    for key, (desc, _) in options.items():
        print(f"{key}. {desc}")
    choice = get_input("Choose an option", str, condition=lambda x: x in options, error_msg="Invalid choice.")
    options[choice][1]()

# Aggregate/Analysis Commands
def analysis_data(cursor):
    def top_price_changing_stocks():
        results = execute_query(
            cursor,
            """
            SELECT comp_id, AVG(closing_p - opening_p) AS avg_price_change
            FROM stock_price_history
            GROUP BY comp_id
            ORDER BY avg_price_change DESC
            LIMIT 5;
            """,
            fetch=True,
        )
        if results:
            print("Top stocks with the highest average price changes:")
            print(tabulate(results, headers="keys", tablefmt="fancy_grid"))
        else:
            print("No data available for price changes.")

    def total_trade_volume_by_exchange():
        results = execute_query(
            cursor,
            """
            SELECT se.name AS exchange_name, SUM(s.volume) AS total_volume
            FROM stock_exchange se
            JOIN stock_company_lists scl ON se.exchange_id = scl.exchange_id
            JOIN company c ON scl.company_id = c.company_id
            JOIN stock s ON c.stock_id = s.stock_id
            GROUP BY se.name
            ORDER BY total_volume DESC;
            """,
            fetch=True,
        )
        if results:
            print("Total trade volume by stock exchange:")
            print(tabulate(results, headers="keys", tablefmt="fancy_grid"))
        else:
            print("No trade volume data available.")

    def average_market_cap_by_sector():
        results = execute_query(
            cursor,
            """
            SELECT sector, AVG(market_cap) AS avg_market_cap
            FROM company
            GROUP BY sector
            ORDER BY avg_market_cap DESC;
            """,
            fetch=True,
        )
        if results:
            print("Sector-wise average market capitalization:")
            print(tabulate(results, headers="keys", tablefmt="fancy_grid"))
        else:
            print("No market capitalization data available.")

    def popular_stocks_in_portfolios():
        results = execute_query(
            cursor,
            """
            SELECT c.name AS stock_name, SUM(pa.quantity_held) AS total_held
            FROM portfolio_assets pa
            JOIN company c ON pa.stock_symbol = c.stock_symbol
            GROUP BY c.name
            ORDER BY total_held DESC
            LIMIT 5;
            """,
            fetch=True,
        )
        if results:
            print("Most popular stocks in portfolios:")
            print(tabulate(results, headers="keys", tablefmt="fancy_grid"))
        else:
            print("No portfolio assets data available.")

    def avg_price_trends():
        results = execute_query(
            cursor,
            """
            SELECT year, AVG(closing_p) AS avg_closing_price
            FROM stock_price_history
            GROUP BY year
            ORDER BY year;
            """,
            fetch=True,
        )
        if results:
            print("Average stock price trends by year:")
            print(tabulate(results, headers="keys", tablefmt="fancy_grid"))
        else:
            print("No stock price history data available.")

    options = {
        "1": ("Top stocks by price changes", top_price_changing_stocks),
        "2": ("Total trade volume by stock exchange", total_trade_volume_by_exchange),
        "3": ("Average market capitalization by sector", average_market_cap_by_sector),
        "4": ("Most popular stocks in portfolios", popular_stocks_in_portfolios),
        "5": ("Average stock price trends by year", avg_price_trends),
    }

    for key, (desc, _) in options.items():
        print(f"{key}. {desc}")
    choice = get_input("Choose an analysis option", str, condition=lambda x: x in options, error_msg="Invalid choice.")
    options[choice][1]()

# Deletion Commands
def delete_data(cursor, connection):
    def delete_inactive_investors():
        inactivity_years = get_input("Enter number of years of inactivity", int, condition=lambda x: x >= 0, error_msg="Years must be non-negative.")
        confirmation = get_input("Are you sure you want to delete inactive investors? (yes/no)", str, condition=lambda x: x.lower() in ['yes', 'no'])
        if confirmation.lower() == 'yes':
            try:
                execute_query(
                    cursor,
                    """
                    DELETE FROM investor
                    WHERE investor_id NOT IN (
                        SELECT DISTINCT investor_id
                        FROM portfolio_assets
                        WHERE updated_year >= YEAR(CURDATE()) - %s
                    );
                    """,
                    (inactivity_years,),
                )
                connection.commit()
                print("Inactive investors deleted successfully.")
            except Exception as e:
                connection.rollback()
                print(f"Failed to delete inactive investors: {e}")
        else:
            print("Operation cancelled.")

    def delete_inactive_brokers():
        inactivity_years = get_input("Enter number of years of inactivity", int, condition=lambda x: x >= 0, error_msg="Years must be non-negative.")
        confirmation = get_input("Are you sure you want to delete inactive brokers? (yes/no)", str, condition=lambda x: x.lower() in ['yes', 'no'])
        if confirmation.lower() == 'yes':
            try:
                execute_query(
                    cursor,
                    """
                    DELETE FROM broker
                    WHERE broker_id NOT IN (
                        SELECT DISTINCT broker_id
                        FROM investor
                        WHERE broker_id IS NOT NULL
                    )
                    AND broker_id NOT IN (
                        SELECT DISTINCT broker_id
                        FROM institutional_trader
                    )
                    AND broker_id NOT IN (
                        SELECT DISTINCT broker_id
                        FROM company_investors
                    )
                    AND EXISTS (
                        SELECT 1 FROM stock_exchange
                        WHERE YEAR(CURDATE()) - %s > 0
                    );
                    """,
                    (inactivity_years,),
                )
                connection.commit()
                print("Inactive brokers deleted successfully.")
            except Exception as e:
                connection.rollback()
                print(f"Failed to delete inactive brokers: {e}")
        else:
            print("Operation cancelled.")

    def delist_stocks():
        market_cap_threshold = get_input(
            "Enter market capitalization threshold for delisting", float, condition=lambda x: x >= 0, error_msg="Market cap must be non-negative."
        )
        confirmation = get_input("Are you sure you want to delist stocks below this market cap? (yes/no)", str, condition=lambda x: x.lower() in ['yes', 'no'])
        if confirmation.lower() == 'yes':
            try:
                execute_query(
                    cursor,
                    """
                    DELETE FROM portfolio_assets
                    WHERE stock_symbol IN (SELECT stock_symbol FROM company WHERE market_cap < %s);
                    """,
                    (market_cap_threshold,),
                )
                connection.commit()
                execute_query(
                    cursor,
                    """
                    DELETE FROM stock_price_history
                    WHERE comp_id IN (SELECT company_id FROM company WHERE market_cap < %s);
                    """,
                    (market_cap_threshold,),
                )
                connection.commit()
                execute_query(
                    cursor,
                    """
                    DELETE FROM stock_company_lists
                    WHERE company_id IN (SELECT company_id FROM company WHERE market_cap < %s);
                    """,
                    (market_cap_threshold,),
                )
                connection.commit()
                execute_query(
                    cursor,
                    """
                    DELETE FROM predictions
                    WHERE company_id IN (SELECT company_id FROM company WHERE market_cap < %s);
                    """,
                    (market_cap_threshold,),
                )
                connection.commit()
                execute_query(
                    cursor,
                    """
                    DELETE FROM company_investors
                    WHERE company_id IN (SELECT company_id FROM company WHERE market_cap < %s);
                    """,
                    (market_cap_threshold,),
                )
                connection.commit()
                execute_query(
                    cursor,
                    """
                    DELETE FROM company
                    WHERE market_cap < %s;
                    """,
                    (market_cap_threshold,),
                )
                connection.commit()
                print("Stocks delisted successfully.")
            except Exception as e:
                connection.rollback()
                print(f"Failed to delist stocks: {e}")
        else:
            print("Operation cancelled.")

    options = {
        "1": ("Delete inactive investors", delete_inactive_investors),
        "2": ("Delete inactive brokers", delete_inactive_brokers),
        "3": ("Delist stocks below a market cap", delist_stocks),
    }

    for key, (desc, _) in options.items():
        print(f"{key}. {desc}")
    choice = get_input("Choose a deletion option", str, condition=lambda x: x in options, error_msg="Invalid choice.")
    options[choice][1]()

# Insertion Commands
def insert_data(cursor, connection):
    def add_new_investor():
        name = get_input("Enter investor's name")
        email = get_input("Enter investor's email")
        account_type = get_input("Enter account type (individual/institutional)")
        broker_id_input = input("Enter broker ID (leave blank if none): ").strip()
        broker_id = int(broker_id_input) if broker_id_input else None
        try:
            execute_query(
                cursor,
                """
                SELECT MAX(investor_id) AS max_id FROM investor;
                """,
            )
            max_id = cursor.fetchone()["max_id"]
            if max_id is None:
                max_id = 0
            max_id += 1
            execute_query(
                cursor,
                """
                INSERT INTO investor (investor_id, name, email, account_type, broker_id)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (max_id, name, email, account_type, broker_id),
            )
            connection.commit()
            print("New investor added successfully.")
        except Exception as e:
            connection.rollback()
            print(f"Failed to add new investor: {e}")

    def add_new_portfolio():
        portfolio_name = get_input("Enter portfolio name")
        value = get_input("Enter portfolio value", float, condition=lambda x: x >= 0, error_msg="Value must be non-negative.")
        creation_date = get_date_input("Enter creation date")
        investor_id = get_input("Enter investor ID", int, condition=lambda x: x > 0, error_msg="Investor ID must be positive.")
        try:
            execute_query(
                cursor,
                """
                INSERT INTO portfolio_ages VALUES (%s, %s, %s, %s);
                """,
                (creation_date.day, creation_date.month, creation_date.year, 2024-creation_date.year),
            )
            connection.commit()
            execute_query(
                cursor,
                """
                SELECT MAX(portfolio_id) AS max_id FROM portfolio;
                """,
            )
            max_id = cursor.fetchone()["max_id"]
            if max_id is None:
                max_id = 0
            max_id += 1
            execute_query(
                cursor,
                """
                INSERT INTO portfolio (portfolio_id, name, value, creation_day, creation_month, creation_year, investor_id)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                """,
                (max_id, portfolio_name, value, creation_date.day, creation_date.month, creation_date.year, investor_id),
            )
            connection.commit()
            print("New portfolio created successfully.")
        except Exception as e:
            connection.rollback()
            print(f"Failed to add new portfolio: {e}")

    def add_new_broker():
        name = get_input("Enter broker's name")
        license_type = get_input("Enter broker's license type")
        firm = get_input("Enter firm name")
        commission_rate = get_input("Enter commission rate", float, condition=lambda x: x >= 0, error_msg="Commission rate must be non-negative.")
        exchange_id = get_input("Enter exchange ID", int, condition=lambda x: x > 0, error_msg="Exchange ID must be positive.")
        try:
            execute_query(
                cursor,
                """
                SELECT MAX(broker_id) AS max_id FROM broker;
                """,
            )
            max_id = cursor.fetchone()["max_id"]
            if max_id is None:
                max_id = 0
            max_id += 1
            execute_query(
                cursor,
                """
                INSERT INTO broker (broker_id, name, license, firm, commission_rate, exchange_id)
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (max_id, name, license_type, firm, commission_rate, exchange_id),
            )
            connection.commit()
            print("New broker added successfully.")
        except Exception as e:
            connection.rollback()
            print(f"Failed to add new broker: {e}")
            
    def add_new_stock():
        symbol = get_input("Enter stock symbol")
        price = get_input("Enter stock price", float, condition=lambda x: x >= 0, error_msg="Price must be non-negative.")
        volume = get_input("Enter trading volume", int, condition=lambda x: x >= 0, error_msg="Volume must be non-negative.")
        try:
            price_per_vol = price / volume
            execute_query(
                cursor,
                """
                INSERT INTO price_per_vols (price, volume, price_per_vol)
                VALUES (%s, %s, %s)
                """,
                (price, volume, price_per_vol),
            )
            connection.commit()
            execute_query(
                cursor,
                """
                INSERT INTO stock (stock_id, price, volume)
                VALUES (%s, %s, %s)
                """,
                (symbol, price, volume),
            )
            connection.commit()
            print("New stock added successfully.")
        except Exception as e:
            connection.rollback()
            print(f"Failed to add new stock: {e}")

    options = {
        "1": ("Add new investor", add_new_investor),
        "2": ("Add new portfolio", add_new_portfolio),
        "3": ("Add new broker", add_new_broker),
        "4": ("Add new stock", add_new_stock),
    }

    for key, (desc, _) in options.items():
        print(f"{key}. {desc}")
    choice = get_input("Choose an insertion option", str, condition=lambda x: x in options, error_msg="Invalid choice.")
    options[choice][1]()

def main():
    connection = connect_to_database()
    cursor = connection.cursor()

    try:
        while True:
            print("\nMain Menu:")
            print("1. Retrieve Data")
            print("2. Update Data")
            print("3. Perform Analysis")
            print("4. Delete Data")
            print("5. Insert Data")
            print("6. Exit")
            choice = get_input("Choose an action", str, condition=lambda x: x in ['1','2','3','4','5','6'], error_msg="Invalid choice.")

            if choice == "1":
                retrieve_data(cursor)
            elif choice == "2":
                update_data(cursor, connection)
            elif choice == "3":
                analysis_data(cursor)
            elif choice == "4":
                delete_data(cursor, connection)
            elif choice == "5":
                insert_data(cursor, connection)
            elif choice == "6":
                print("Exiting the program.")
                break
        connection.commit()
    except Exception as e:
        print(f"An error occurred: {e}")
    finally:
        cursor.close()
        connection.close()

if __name__ == "__main__":
    main()
