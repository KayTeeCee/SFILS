import csv
import os
import sys
from pymongo import MongoClient, ASCENDING

def clean_header(header):
    return header.split("\n")[0].strip().lower()

def to_int(value):
    try:
        return int(str(value).strip())
    except (ValueError, TypeError):
        return None

def import_data(csv_path):
    db_host = os.getenv("DB_HOST", "localhost")
    db_port = int(os.getenv("DB_PORT", "27017"))
    db_name = os.getenv("DB_NAME", "SF_library")

    client = MongoClient(host = db_host, port = db_port)
    client.drop_database(db_name)
    db = client[db_name]

    libraries = {}
    patron_types = {}
    patron_ids = {}
    patrons = []
    activity = []
    next_id = 1

    with open(csv_path, newline = "", encoding = "utf-8-sig") as f:
        reader = csv.reader(f)
        columns = [clean_header(h) for h in next(reader)]

        for values in reader:
            row = dict(zip(columns, values))

            lib_code = row.get("home library code", "").strip()
            type_code = to_int(row.get("patron type code"))
            if not lib_code or type_code is None:
                continue

            libraries[lib_code] = row.get("home library definition", "").strip()
            patron_types[type_code] = row.get("patron type definition", "").strip()

            age_range = row.get("age range", "").strip()
            reg_year = to_int(row.get("year patron registered"))
            notice = row.get("notification preference code", "").strip()
            has_email = row.get("provided email address", "").strip() == "Yes"
            in_sf = row.get("within san francisco county", "").strip() == "Yes"

            profile = (type_code, age_range, reg_year, notice, has_email, in_sf)
            if profile not in patron_ids:
                patron_ids[profile] = next_id
                patrons.append({
                    "patron_id": next_id,
                    "patron_type_code": type_code,
                    "age_range": age_range,
                    "registered_year": reg_year,
                    "notice_medium_code": notice,
                    "has_email": has_email,
                    "within_sf_county": in_sf
                })
                next_id += 1

            activity.append({
                "patron_id": patron_ids[profile],
                "home_library_code": lib_code,
                "age_range": age_range,
                "checkout_total": to_int(row.get("total checkouts")) or 0,
                "renewal_total": to_int(row.get("total renewals")) or 0,
                "active_month": row.get("circulation active month", "").strip() or None,
                "active_year": to_int(row.get("circulation active year"))
            })

            if len(activity) >= 5000:
                db.patron_activity.insert_many(activity)
                activity = []

    if activity:
        db.patron_activity.insert_many(activity)
    db.patrons.insert_many(patrons)
    db.libraries.insert_many(
        [{"_id": code, "home_library_definition": name} for code, name in libraries.items()]
    )
    db.patron_types.insert_many(
        [{"_id": code, "patron_type_definition": name} for code, name in patron_types.items()]
    )

    db.patrons.create_index("patron_id", unique = True)
    db.patrons.create_index([("age_range", ASCENDING)])
    db.patron_activity.create_index("patron_id")
    db.patron_activity.create_index([("age_range", ASCENDING)])
    db.patron_activity.create_index([("active_year", ASCENDING), ("active_month", ASCENDING)])
    db.patron_activity.create_index("home_library_code")

    print(f"Imported {db.patrons.count_documents({})} patrons, "
          f"{db.patron_activity.count_documents({})} activity records, "
          f"{db.libraries.count_documents({})} libraries, "
          f"{db.patron_types.count_documents({})} patron types.")

if __name__ == "__main__":
    if len(sys.argv) == 2:
        csv_path = sys.argv[1]
    else:
        csv_path = input("Enter the full path to the CSV file: ").strip().strip('"')
    import_data(csv_path)
