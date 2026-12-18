from di.container import Container
from web.module.game_module import create_app


def main() -> None:
    container = Container()
    app = create_app(container)
    app.run(host="127.0.0.1", port=5000)


if __name__ == "__main__":
    main()
