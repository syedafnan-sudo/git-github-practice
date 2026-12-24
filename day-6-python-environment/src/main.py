def greet(name: str) -> str:
    return f"Hello, {name} ! Welcome to the Python environment."


def main() -> None:
    message = greet("Afnan")
    print(message)


if __name__ == "__main__":
    main()
