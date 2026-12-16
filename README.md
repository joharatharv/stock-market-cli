## 📈 Stock Market CLI Database Manager

A command-line interface (CLI) system to manage and analyze a stock market database, implemented in **Python** with a **MySQL** backend. This system supports data retrieval, insertion, updates, deletion, and custom analytics queries, offering a complete interface to interact with a stock trading ecosystem.

---

### 📌 Features

#### 🔍 Retrieve Data

* List stocks with high trading volume
* Find brokers with high commission rates
* View top stocks by sector
* Get average portfolio value per investor
* Search companies by name

#### ✏️ Update Data

* Modify stock price and trading volume
* Change broker commission rates
* Update portfolio values

#### 📊 Perform Analysis

* Top 5 stocks by average price change
* Total trade volume by stock exchange
* Average market capitalization by sector
* Most popular stocks in portfolios
* Average stock price trends over the years

#### 🗑️ Delete Data

* Remove inactive investors
* Remove inactive brokers
* Delete stocks with market cap below threshold

#### ➕ Insert Data

* Add new investors
* Create new portfolios
* Register new brokers
* Insert new stock listings

---

### 🛠️ Setup

1. **Clone this repository**

   ```bash
   git clone https://github.com/AksSC/stock-market-cli
   cd stock-market-cli
   ```

2. **Set up MySQL**

   * Create a database called `StockMarket`
   * Run the provided [`init.sql`](./init.sql) script to initialize the schema and insert base data:

     ```bash
     mysql -u your_user -p StockMarket < init.sql
     ```

3. **Configure your database credentials in `script.py`**

   ```python
   DB_CONFIG = {
       "host": "localhost",
       "user": "your_mysql_user",
       "password": "your_mysql_password",
       "database": "StockMarket",
   }
   ```

4. **Install required packages**

   ```bash
   pip install pymysql tabulate
   ```

5. **Run the CLI**

   ```bash
   python3 script.py
   ```

---

### 🧠 Concepts Used

* SQL query design (joins, aggregation, deletion across related tables)
* Python-MySQL integration via `pymysql`
* Command-line interaction using modular, menu-based design
* Data validation and error handling
* Tabular output formatting with `tabulate`

---

### 📂 Project Structure

```
.
├── script.py        # Main CLI logic
├── init.sql         # Database schema and setup
├── README.md        # Project overview and instructions
```

---

### 📌 Notes

* Built as part of a database systems course team project.
* Replace credentials in `script.py` before running.
* No external frameworks used — the project is designed to be simple, portable, and educational.
* Refer to video for demonstration of project.
