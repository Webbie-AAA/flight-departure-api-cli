from rich.theme import Theme
import requests
from rich.prompt import Prompt
from rich.console import Console
from argparse import ArgumentParser
import json
import os
from rich.traceback import install
from datetime import datetime
from rich.terminal_theme import MONOKAI
install()


console = Console(record=True)


def get_airport_lat_lon_from_JSON(iata):
    airports = load_airport_JSON()
    for airport in airports:
        if airport.get("iata") == iata:
            return airport.get("lat"), airport.get("lon")
    raise ValueError(f"Airport {iata} not found.")
    ...


def load_weather_for_location(iata: str) -> dict:
    """Given an airport IATA, load the current weather for that location"""
    api_key = os.getenv("VISUAL_CROSSING_API_KEY")
    lat, lon = get_airport_lat_lon_from_JSON(iata)
    url = f"https://weather.visualcrossing.com/VisualCrossingWebServices/rest/services/timeline/{lat},{lon}/today?key={api_key}&unitGroup=metric&include=current"
    response = requests.get(url)
    if response.status_code == 200:
        data = response.json()
        current = data.get("currentConditions", {})
        return {
            "Weather": current.get("conditions"),
            "temperature": current.get("temp")
        }
    else:
        raise Exception(
            f"Request failed with status code: {response.status_code}")
    ...


def render_flights(flights: list) -> None:
    """Render a list of flights to the console using the Rich Library

    Consider using Panels, Grids, Tables or any of the more advanced
    features of the library"""
    from rich.table import Table
    airport_data = load_airport_JSON()
    table = Table(title="Flight Departures", style="cyan")
    table.add_column("Flight No.", justify="center", style="bold cyan")
    table.add_column("Departure Time", justify="center", style="green")
    table.add_column("Destination", justify="left", style="magenta")
    table.add_column("Delayed", justify="center", style="red")
    table.add_column("Weather", justify="center", style="rosy_brown")
    table.add_column("Temp", justify="center", style="green1")

    for flight in flights:
        arr_iata = flight.get("arr_iata", "N/A")
        destination = arr_iata
        for airport in airport_data:
            if airport.get("iata") == arr_iata:
                destination = airport.get("name", arr_iata)
                break

        delay_minutes = flight.get("dep_delayed")
        if delay_minutes and delay_minutes > 0:
            delayed = f"{delay_minutes} min"
        else:
            delayed = "No"

        try:
            weather_data = load_weather_for_location(arr_iata)
            weather_str = weather_data.get("Weather", "N/A")
            temp_str = str(weather_data.get("temperature", "N/A"))
        except Exception:
            weather_str = "N/A"
            temp_str = "N/A"

        table.add_row(
            flight.get("flight_iata", "N/A"),
            flight.get("dep_time", "N/A"),
            destination,
            delayed,
            weather_str,
            temp_str)

    console.print(table)


def get_flights_from_iata(iata):
    API_key = os.getenv("AIRLABS_API_KEY")
    url = f"https://airlabs.co/api/v9/schedules?dep_iata={iata}&api_key={API_key}"

    response = requests.get(url)
    if response.status_code == 200:
        data = response.json()
        return data["response"]
    else:
        raise Exception(
            f"Request failed with status code: {response.status_code}")


def load_airport_JSON():
    with open("airports.json") as f:
        airport_data = json.load(f)
        return airport_data


def find_airport_iata(airport_choice):
    iata = airport_choice.get("iata")
    if not iata:
        console.print(f"No IATA code for the airline")
    return iata


def find_airport_by_name(name: str, airports: list[dict]):
    name = name.strip().lower()
    airport_matches = []
    for airport in airports:
        if airport.get("name"):
            if name in airport["name"].lower():
                airport_matches.append(airport["name"])
    if not airport_matches:
        raise Exception("No matching airports found")
    return airport_matches


def user_airport_choice_prompting(airport_matches: list):
    if len(airport_matches) >= 1:
        PossibleChoices = [airport_name for airport_name in airport_matches]
        airport = Prompt.ask(
            "Multiple airports found, please choose one: ", choices=PossibleChoices)
        return airport
    return airport_matches[0]


def airport_choice_details(airport_data: str, airport_choice):
    for airport in airport_data:
        if airport["name"] == airport_choice:
            return airport


def export_to_json(flights: list, airport_name: str) -> str:
    """Export flight data to JSON file"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    json_file = f"flight_search_{timestamp}.json"

    export_data = {
        "airport": airport_name,
        "timestamp": datetime.now().isoformat(),
        "flights": flights
    }

    with open(json_file, "w", encoding="utf-8") as f:
        json.dump(export_data, f, indent=2)

    return json_file


def export_to_html(airport_name: str) -> str:
    """Export console output to HTML file"""
    html = console.export_html(inline_styles=True, clear=False)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    html_file = f"flight_search_{timestamp}.html"

    with open(html_file, "w", encoding="utf-8") as f:
        f.write(html)

    return html_file


def main():
    parser = ArgumentParser()
    parser.add_argument("--airport", required=True, type=str)
    parser.add_argument("--export", type=str, choices=[
                        "json", "html"], default="html", help="Export format json or HTML [default HTML]")
    arg = parser.parse_args()
    airport_data = load_airport_JSON()
    airport_matches = find_airport_by_name(arg.airport, airport_data)
    airport_choice = user_airport_choice_prompting(airport_matches)
    airport_details_object = airport_choice_details(
        airport_data, airport_choice)
    iata = find_airport_iata(airport_details_object)
    flights = get_flights_from_iata(iata)

    console.print(f"\n[bold cyan]Flight Departures from {airport_choice}")
    render_flights(flights)

    if arg.export == "json":
        output_file = export_to_json(flights, airport_choice)
        console.print(f"[green] Exported to JSON: {output_file}[/green]")
    elif arg.export == "html":
        output_file = export_to_html(airport_choice)
        console.print(f"[green] Exported to HTML: {output_file}[/green]")

    print(f"\nSaved to {output_file}")


if __name__ == '__main__':
    main()
