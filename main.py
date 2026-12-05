import os


def main() -> None:
    src = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    with open(src, "rb") as fh:
        data = fh.read()
    os.makedirs("/output", mode=0o755, exist_ok=True)
    os.chmod("/output", 0o755)
    fd = os.open("/output/entry.png", os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    try:
        os.fchmod(fd, 0o644)
        os.write(fd, data)
    finally:
        os.close(fd)


if __name__ == "__main__":
    main()
