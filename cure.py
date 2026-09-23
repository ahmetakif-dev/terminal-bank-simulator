import json
import urllib.request
from datetime import datetime

def latest_cure():
    # --- Fetch the latest cure data from the API and save it to a JSON file
    url = "https://api.frankfurter.dev/v2/rates?base=USD&quotes=try,eur"
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})

    try:
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode('utf-8'))

            with open('cure.json', 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=4)
                print("\nCure data saved successfully.")
    except Exception as e:
        print(f"Error occurred while fetching cure data: {e}")
    return data

if __name__ == "__main__":
    latest_cure()