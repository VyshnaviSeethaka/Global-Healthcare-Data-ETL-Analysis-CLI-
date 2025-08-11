import argparse
import configparser
import logging
import sys
from api_client import APIClient
from transformer import DataTransformer
from mysql_handler import MySQLHandler
from tabulate import tabulate


def main():
    print(" Calling main() now")
    print(" sys.argv =", sys.argv)

    logging.basicConfig(level=logging.INFO)

    config = configparser.ConfigParser()
    config.read("config.ini")

    db_config = dict(config["mysql"])
    print(" DB Config:", db_config)

    db = MySQLHandler(db_config)
    api = APIClient()
    transformer = DataTransformer()
    print(" DB handler, API client, and transformer initialized")

    parser = argparse.ArgumentParser(description="Healthcare Data ETL CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("create_tables", help="Create DB tables")
    subparsers.add_parser("list_tables", help="List DB tables")

    fetch_parser = subparsers.add_parser("fetch_data", help="Fetch and store data")
    fetch_parser.add_argument("country_code")
    fetch_parser.add_argument("--start", default="2023-01-01")
    fetch_parser.add_argument("--end", default="2023-03-01")

    query_total = subparsers.add_parser("query_total", help="Query total cases")
    query_total.add_argument("country")

    query_deaths = subparsers.add_parser("query_total_deaths", help="Query total deaths")
    query_deaths.add_argument("country")

    query_avg = subparsers.add_parser("query_avg_new_cases", help="Query average new cases")
    query_avg.add_argument("country")

    query_summary = subparsers.add_parser("query_summary", help="Query summary stats")
    query_summary.add_argument("country")

    args = parser.parse_args()
    print(" Parsed args:", vars(args))

    if args.command == "create_tables":
        print("🛠 Creating tables...")
        db.create_tables()

        table_data = [
            ["Table", "Status"],
            ["daily_cases", " Created (if not exists)"]
        ]
        print(tabulate(table_data, headers="firstrow", tablefmt="grid"))


    elif args.command == "list_tables":
        print(" Listing tables...")
        tables = db.list_tables()
        print(tabulate(tables, headers=["Tables"], tablefmt="grid"))


    elif args.command == "fetch_data":
        print(f" Fetching data for {args.country_code} from {args.start} to {args.end}...")
        raw = api.fetch_data(args.country_code, args.start, args.end)
        print(f" Raw data count: {len(raw)}")

        if args.country_code == "IND":
            location_name = "India"
        else:
            location_name = args.country_code  # fallback

        for r in raw:
            r["location"] = location_name

        df = transformer.clean_and_transform(raw)
        print(f" Cleaned records: {len(df)}")
        db.insert_data("daily_cases", df.to_dict(orient="records"))
        print(f" Inserted {len(df)} records.")

        summary_data = [
            ["Country", location_name],
            ["Records Inserted", len(df)],
            ["Date Range", f"{args.start} to {args.end}"]
        ]
        print(tabulate(summary_data, headers=["Field", "Value"], tablefmt="grid"))


    elif args.command == "query_total":
        print(f" Querying total cases for {args.country}")
        result = db.query_total_cases(args.country)
        summary = [["Total new cases", result[0] if result else 0]]
        print(tabulate(summary, headers=["Metric", "Value"], tablefmt="grid"))


    elif args.command == "query_total_deaths":
        print(f" Querying total deaths for {args.country}")
        result = db.query_total_deaths(args.country)
        summary = [["Total deaths", result[0] if result else 0]]
        print(tabulate(summary, headers=["Metric", "Value"], tablefmt="grid"))


    elif args.command == "query_avg_new_cases":
        print(f" Querying average new cases for {args.country}")
        result = db.query_avg_new_cases(args.country)
        if result:
            summary = [["Avg. new cases/day", f"{result[0]:.2f}"]]
            print(tabulate(summary, headers=["Metric", "Value"], tablefmt="grid"))
        else:
            print("No data found.")

    elif args.command == "query_summary":
        print(f" Querying summary for {args.country}")
        result = db.query_summary(args.country)
        if result:
            summary_data = [
                ["Total new cases", result[0]],
                ["Total deaths", result[1]],
                ["Avg new cases/day", f"{result[2]:.2f}"],
                ["Avg new deaths/day", f"{result[3]:.2f}"],
            ]
            print(f" Summary for {args.country}:")
            print(tabulate(summary_data, headers=["Metric", "Value"], tablefmt="grid"))
        else:
            print("No data found.")


    db.close()
    print(" Connection closed.")

if __name__ == "__main__":
    main()
