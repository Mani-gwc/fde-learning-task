
import csv
import json
import logging
import re

logging.basicConfig(
    filename="errors.log",
    filemode="w",
    level=logging.ERROR,
    format="%(levelname)s: %(message)s"
)


class CustomerCleaner:

    def process(self):
        customers = []
        seen_ids = set()

        with open("customer.csv", "r", encoding="utf-8", newline="") as csv_file:
            csv_reader = csv.DictReader(csv_file)

            for row_number, line in enumerate(csv_reader, start=2):

                errors = []

                customer_id = (line.get("customer_id") or "").strip()
                name = (line.get("name") or "").strip()
                email = (line.get("email") or "").strip().lower()
                age = (line.get("age") or "").strip()
                city = (line.get("city") or "").strip()

                # Customer ID validation
                try:
                    customer_id = int(customer_id)

                    if customer_id <= 0:
                        errors.append("Customer ID must be positive")
                    elif customer_id in seen_ids:
                        errors.append("Duplicate customer ID")

                except ValueError:
                    errors.append("Invalid or missing customer ID")

                # Name validation
                if not name:
                    errors.append("Name is required")

                # Email validation
                if not email:
                    errors.append("Email is required")
                elif not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
                    errors.append("Invalid email format")

                # Age validation
                try:
                    age = int(age)

                    if not 1 <= age <= 120:
                        errors.append("Age must be between 1 and 120")

                except ValueError:
                    errors.append("Invalid or missing age")

                # City validation
                if not city:
                    errors.append("City is required")

                # Extra columns validation
                if None in line:
                    errors.append("Unexpected extra columns")

                # Log all errors and skip invalid row
                if errors:
                    logging.error(
                        f"Row {row_number} | "
                        f"Customer ID: {customer_id} | "
                        f"{' | '.join(errors)}"
                    )
                    continue

                # Store valid and cleaned record
                customers.append({
                    "customer_id": customer_id,
                    "name": name,
                    "email": email,
                    "age": age,
                    "city": city
                })

                seen_ids.add(customer_id)

        with open("clean.json", "w", encoding="utf-8") as json_file:
            json.dump(customers, json_file, indent=4)

        print(f"Successfully processed {len(customers)} valid customers")


try:
    cleaner = CustomerCleaner()
    cleaner.process()

except FileNotFoundError as e:
    logging.error(str(e))
    print("Input file not found")

except (OSError, csv.Error) as e:
    logging.error(str(e))
    print("File processing failed")
