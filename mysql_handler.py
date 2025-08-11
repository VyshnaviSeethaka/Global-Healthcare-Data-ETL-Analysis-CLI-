import pymysql
import logging
from tabulate import tabulate

logger = logging.getLogger("mysql_handler")

class MySQLHandler:
    def __init__(self, config):
        self.conn = pymysql.connect(
            host=config.get("host"),
            port=int(config.get("port", 3306)),
            user=config.get("user"),
            password=config.get("password"),
            database=config.get("database")
        )
        logger.info(" Connected to MySQL database.")
        self.cursor = self.conn.cursor()

    def create_tables(self):
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS daily_cases (
                report_date DATE,
                location VARCHAR(100),
                new_cases INT,
                new_deaths INT,
                PRIMARY KEY (report_date, location)
            );
        """)
        self.conn.commit()
        logger.info(" Table 'daily_cases' created (if not exists).")

    def list_tables(self):
        self.cursor.execute("SHOW TABLES;")
        return self.cursor.fetchall()

    def insert_data(self, table, records):
        try:
            for row in records:
                self.cursor.execute(f"""
                    INSERT INTO {table} (report_date, location, new_cases, new_deaths)
                    VALUES (%s, %s, %s, %s)
                    ON DUPLICATE KEY UPDATE
                        new_cases = VALUES(new_cases),
                        new_deaths = VALUES(new_deaths);
                """, (
                    row.get("date"),
                    row.get("location"),
                    row.get("new_cases", 0),
                    row.get("new_deaths", 0)
                ))
            self.conn.commit()
        except Exception as e:
            logger.error(f" Error inserting data: {e}")

    def query_total_cases(self, country):
        self.cursor.execute("""
            SELECT SUM(new_cases) FROM daily_cases WHERE location = %s;
        """, (country,))
        return self.cursor.fetchone()

    def query_total_deaths(self, country):
        self.cursor.execute("""
            SELECT SUM(new_deaths) FROM daily_cases WHERE location = %s;
        """, (country,))
        return self.cursor.fetchone()

    def query_avg_new_cases(self, country):
        self.cursor.execute("""
            SELECT AVG(new_cases) FROM daily_cases WHERE location = %s;
        """, (country,))
        return self.cursor.fetchone()

    def query_summary(self, country):
        self.cursor.execute("""
            SELECT 
                SUM(new_cases), 
                SUM(new_deaths), 
                AVG(new_cases), 
                AVG(new_deaths)
            FROM daily_cases
            WHERE location = %s;
        """, (country,))
        return self.cursor.fetchone()

    def close(self):
        self.cursor.close()
        self.conn.close()
        logger.info(" MySQL connection closed.")
    def display_daily_cases_table(self):
        try:
            self.cursor.execute("SELECT * FROM daily_cases ORDER BY date")
            rows = self.cursor.fetchall()
            headers = [desc[0] for desc in self.cursor.description]
            if not rows:
                print(" No records found in daily_cases table.")
                return
            print(tabulate(rows, headers=headers, tablefmt="fancy_grid"))
        except Exception as e:
            logging.error(f" Error displaying daily_cases table: {e}")
    