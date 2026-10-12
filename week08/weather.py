
import argparse
import os
import sys
from pathlib import Path

try:
    from week08.favorites import FavoritesManager
    from week08.weather_api import (
        WeatherAPI,
        format_current_weather,
        format_forecast,
    )
except ModuleNotFoundError:
    from favorites import FavoritesManager
    from weather_api import (
        WeatherAPI,
        format_current_weather,
        format_forecast,
    )


FAVORITES_FILE = Path(__file__).resolve().parent / "favorites.json"


def load_api_key():
    api_key = os.environ.get("WEATHER_API_KEY")
    if api_key:
        return api_key

    try:
        from week08.config import WEATHER_API_KEY
        return WEATHER_API_KEY
    except ImportError:
        try:
            from config import WEATHER_API_KEY
            return WEATHER_API_KEY
        except ImportError:
            return None


def build_parser():
    parser = argparse.ArgumentParser(
        description="Weather command-line application"
    )

    commands = parser.add_subparsers(
        dest="command",
        required=True
    )

    current = commands.add_parser("current")
    current.add_argument("location")

    forecast = commands.add_parser("forecast")
    forecast.add_argument("location")
    forecast.add_argument(
        "--days",
        type=int,
        default=3,
        choices=range(1, 4)
    )

    favorites = commands.add_parser("favorites")
    favorite_commands = favorites.add_subparsers(
        dest="favorites_command",
        required=True
    )

    add = favorite_commands.add_parser("add")
    add.add_argument("name")
    add.add_argument("location")

    favorite_commands.add_parser("list")

    remove = favorite_commands.add_parser("remove")
    remove.add_argument("name")

    return parser


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    manager = FavoritesManager(FAVORITES_FILE)

    if args.command == "favorites":

        if args.favorites_command == "add":
            if manager.add(args.name, args.location):
                print(f"Added favorite: {args.name}")
                return 0

            print("Favorite already exists.", file=sys.stderr)
            return 1

        if args.favorites_command == "list":
            for name, location in manager.list_all().items():
                print(f"{name}: {location}")
            return 0

        if args.favorites_command == "remove":
            if manager.remove(args.name):
                print(f"Removed favorite: {args.name}")
                return 0

            print("Favorite not found.", file=sys.stderr)
            return 1

    api_key = load_api_key()

    if not api_key:
        print("API key is missing.", file=sys.stderr)
        return 1

    client = WeatherAPI(api_key)

    location = manager.get_location(args.location) or args.location

    if args.command == "current":
        data = client.get_current_weather(location)

        if data is None:
            print("Weather request failed.", file=sys.stderr)
            return 1

        print(format_current_weather(data))
        return 0

    if args.command == "forecast":
        data = client.get_forecast(
            location,
            days=args.days
        )

        if data is None:
            print("Forecast request failed.", file=sys.stderr)
            return 1

        print(format_forecast(data))
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
