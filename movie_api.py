import re
import os
import requests

BASE_URL = "https://www.omdbapi.com/"
API_KEY = os.environ.get("OMDB_API_KEY", "fe3a1575")


def movieSearch(query, api_key=API_KEY, response_format="json"):
    query = query.strip()

    if not re.fullmatch(r"[A-Za-z0-9 :'-]+", query):
        print("Try again, use an actual movie title with letters or numbers")
        return None

    data = None
    try:
        response = requests.get(
            BASE_URL,
            params={"t": query, "apikey": api_key, "r": response_format},
            timeout=10
        )

        #The 200 and 400 (omdb returns 401 for bad key)
        if response.status_code == 400:
            print("Bad request..")
        elif response.status_code == 401:
            print("API key invalid.")
        elif response.status_code != 200:
            print(f"Unexpected status: {response.status_code}.")
        else:
            response.raise_for_status()
            payload = response.json()

            # if api returns 200 even when not found; check its flag
            if payload.get("Response") != "True":
                print("Movie not found.")
            else:
                data = {
                    "title": payload["Title"],
                    "year": payload["Year"],
                    "rating": payload["imdbRating"],
                    "id": payload["imdbID"],
                }
    except (requests.RequestException, ValueError, KeyError):
        print("Request fail")

    return data


if __name__ == "__main__":
    print("TEST1, the 200:")
    result = movieSearch("Inception")
    if result:
        print(f"Title : {result['title']}")
        print(f"Year  : {result['year']}")
        print(f"Rating: {result['rating']}")

    print("TEST 2, the 400;") #This one was forced because ombd doesnt return 400 for any empty, missing or bad type, only 200 and 401...
    try:
        r = requests.get("https://httpbin.org/status/400", timeout=10)
        if r.status_code == 400:
            print("Bad request..")
        else:
            print(f"Unexpected status: {r.status_code}.")
    except requests.RequestException:
        print("Request fail")
    
    print("TEST 3, 401 [ombd returns bad key 401]")
    movieSearch("Inception", api_key="not_real_key")

    print("TEST 4: bad input")
    movieSearch("!!!")