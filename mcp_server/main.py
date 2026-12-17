from app import build_mcp_server


def main() -> None:
    server = build_mcp_server()
    server.run(transport="streamable-http")


if __name__ == "__main__":
    main()
