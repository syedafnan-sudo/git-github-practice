import requests
import pandas as pd
import json
from pathlib import Path
from  fastapi import FastAPI


API_URL = "https://jsonplaceholder.typicode.com/users"

app = FastAPI()




def fetch_users():
    response = requests.get(API_URL, timeout=10)
    response.raise_for_status()
    return response.json()


def transform_users(users):
    sample_users = [
        ("Afnan", "afnan", "afnan@example.com", "Bengaluru"),
        ("Vijay", "vijay", "vijay@example.com", "Mysuru"),
        ("Kiran", "kiran", "kiran@example.com", "Mangaluru"),
        ("Rohit", "rohit", "rohit@example.com", "Mumbai"),
        ("Punith", "punith", "punith@example.com", "Pune"),
        ("Rahul", "rahul", "rahul@example.com", "Chennai"),
        ("Navadeep", "navadeep", "navadeep@example.com", "Hyderabad"),
        ("Shreya", "shreya", "shreya@example.com", "Delhi"),
        ("Kumar", "kumar", "kumar@example.com", "Bengaluru"),
        ("Arun", "arun", "arun@example.com", "Kochi")
    ]

    cleaned_users = []

    for user, sample in zip(users, sample_users):
        cleaned_users.append({
            "id": user["id"],
            "name": sample[0],
            "username": sample[1],
            "email": sample[2],
            "city": sample[3]
        })

    return cleaned_users


def save_data(users):
    output_dir = Path("output")
    output_dir.mkdir(exist_ok=True)

    with open(output_dir / "users.json", "w", encoding="utf-8") as file:
        json.dump(users, file, indent=4)

    dataframe = pd.DataFrame(users)

    dataframe.to_csv(output_dir / "users.csv", index=False)
    dataframe.to_excel(output_dir / "users.xlsx", index=False)

    print("Data saved successfully!")
    print("Files created: users.json, users.csv, users.xlsx")

@app.get("/")
def home():
    return {"message": "Day 9 API is running successfully!"}

@app.get("/users")
def get_users():
    users = fetch_users()
    cleaned_users = transform_users(users)
    return {"users": cleaned_users}


def main():
    users = fetch_users()
    cleaned_users = transform_users(users)

    save_data(cleaned_users)

    print(f"Total users processed: {len(cleaned_users)}")


if __name__ == "__main__":
    main()
