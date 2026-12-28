import json
import logging
from pathlib import Path
from pydantic import BaseModel, ValidationError

logging.basicConfig(
    filename="app.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    force=True
)

class AppConfig(BaseModel):
    app_name: str
    version: str
    environment: str
    debug: bool

def load_config():
    config_path = Path("config.json")

    with config_path.open("r",
encoding="utf-8") as file:
        data = json.load(file)

    return AppConfig(**data)

def read_config_file():
    with open("config.json", "r",
encoding="utf-8") as file:
        content = file.read()

    print("\nCONTEXT MANAGER TEST")
    print("--------------------")
    print(content)    

def main():
    try:
        logging.info("Application started.")

        config = load_config()
        logging.info("Configuration loaded Successfully.")

        print("CONFIGURATION DETAILS")
        print("-----------------------")
        print("Application:",
    config.app_name)
        print("Version:", config.version)
        print("Environment:",
    config.environment)
        print("Debug Mode:", config.debug)

        read_config_file()

        logging.info("Application completed successfully.")

    except FileNotFoundError:
        print("Error: Configuration file not found.")
        logging.error("Configuration file not found.")

    except json.JSONDecodeError:
        print("Error: Invalid JSON format.")

    except ValidationError as error:
       print("Configuration validation failed:")
       print(error)
       logging.error("Configuration validation failed: %s", error)


if __name__ == "__main__":
    main()