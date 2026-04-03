import requests
import csv
import time

API_KEY = "AIzaSyD8kye8p4ABHbBZneVUfZyShba9VMeeDVY"

SEARCH_URL = "https://places.googleapis.com/v1/places:searchText"
DETAILS_URL_BASE = "https://places.googleapis.com/v1/places"

CITY = "Houston, TX"
OUTPUT_FILE = "no_website_leads.csv"

SEARCH_FIELD_MASK = "places.id,places.displayName,places.formattedAddress,places.rating"
DETAILS_FIELD_MASK = "id,displayName,formattedAddress,nationalPhoneNumber,websiteUri,rating"

# Wider list of industries
QUERIES = [
    f"plumbers in {CITY}",
    f"roofers in {CITY}",
    f"HVAC contractors in {CITY}",
    f"foundation repair in {CITY}",
    f"pressure washing in {CITY}",
    f"landscapers in {CITY}",
    f"tree service in {CITY}",
    f"electricians in {CITY}",
    f"handyman in {CITY}",
    f"garage door repair in {CITY}",
    f"fence contractors in {CITY}",
    f"painting contractors in {CITY}",
    f"flooring contractors in {CITY}",
    f"window cleaning in {CITY}",
    f"pool cleaning in {CITY}",
    f"junk removal in {CITY}",
    f"moving companies in {CITY}",
    f"auto repair shops in {CITY}",
    f"tire shops in {CITY}",
    f"body shops in {CITY}",
    f"tow truck services in {CITY}",
    f"car detailing in {CITY}",
    f"barbershops in {CITY}",
    f"nail salons in {CITY}",
    f"pet groomers in {CITY}",
    f"cleaning services in {CITY}",
    f"pest control in {CITY}",
    f"concrete contractors in {CITY}",
    f"masonry contractors in {CITY}",
    f"welding services in {CITY}",
]

SEARCH_HEADERS = {
    "Content-Type": "application/json",
    "X-Goog-Api-Key": API_KEY,
    "X-Goog-FieldMask": SEARCH_FIELD_MASK
}


def search_places(query: str) -> list:
    body = {
        "textQuery": query,
        "pageSize": 20
    }

    response = requests.post(SEARCH_URL, headers=SEARCH_HEADERS, json=body, timeout=30)

    if response.status_code != 200:
        print(f"Search failed for query: {query}")
        print(response.text)
        return []

    data = response.json()
    return data.get("places", [])


def get_place_details(place_id: str) -> dict:
    url = f"{DETAILS_URL_BASE}/{place_id}"
    headers = {
        "X-Goog-Api-Key": API_KEY,
        "X-Goog-FieldMask": DETAILS_FIELD_MASK
    }

    response = requests.get(url, headers=headers, timeout=30)

    if response.status_code != 200:
        print(f"Details failed for place_id: {place_id}")
        print(response.text)
        return {}

    return response.json()


def main():
    seen_ids = set()
    leads = []

    for query in QUERIES:
        print(f"\nSearching: {query}")
        places = search_places(query)

        for place in places:
            place_id = place.get("id")
            if not place_id or place_id in seen_ids:
                continue

            seen_ids.add(place_id)

            details = get_place_details(place_id)
            if not details:
                continue

            website = details.get("websiteUri")
            if website:
                continue

            name = details.get("displayName", {}).get("text", "")
            rating = details.get("rating", "")
            phone = details.get("nationalPhoneNumber", "")
            address = details.get("formattedAddress", "")

            lead = {
                "Name": name,
                "Industry Query": query,
                "Rating": rating,
                "Phone": phone,
                "Address": address,
                "Website": ""
            }

            leads.append(lead)
            print(f"Added: {name}")

            # Small delay so you do not hammer the API too hard
            time.sleep(0.15)

    if not leads:
        print("\nNo businesses without websites were found.")
        return

    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=["Name", "Industry Query", "Rating", "Phone", "Address", "Website"]
        )
        writer.writeheader()
        writer.writerows(leads)

    print(f"\nSaved {len(leads)} leads to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()