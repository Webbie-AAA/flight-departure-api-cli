from requests import get
import requests
import countryflag


class APIError(Exception):
    """Describes an error triggered by a failing API call."""

    def __init__(self, message: str, code: int = 500):
        """Creates a new APIError instance."""
        super().__init__(message)
        self.message = message
        self.code = code


def fetch_data(country_name: str) -> dict:
    """Returns a dict of country data from the API."""
    response = requests.get(
        f"https://restcountries.com/v3.1/name/{country_name}")

    status_code = response.status_code

    if status_code == 404:
        raise APIError("Unable to locate matching country.", status_code)

    if status_code == 500:
        raise APIError("Unable to connect to server.")

    return response.json()[0]


def print_data(country_data: dict):
    """Displays country data from a dict."""

    print(" "*5)
    print("---")
    country_name = country_data["name"]['common']
    print(f"{country_name} {countryflag.getflag(country_name)}")
    languages = (list(country_data["languages"].values()))
    print(f"languages: {", ".join([x for x in languages])}")


def main():
    """Repeatedly prompts the user for country names and displays the result."""
    print(" ")
    print("####################")
    print("Welcome to the REST Countries Searcher")
    print("####################")
    print(" ")

    while 1:
        entry = input("Search for a country: ")
        print(f"You searched for: {entry}")
        print("Fetching...")
        print(" ")
        try:
            country_data = fetch_data(entry)
            print_data(country_data)
        except APIError as e:
            print(e.message)
        print(" ")


if __name__ == "__main__":
    main()
