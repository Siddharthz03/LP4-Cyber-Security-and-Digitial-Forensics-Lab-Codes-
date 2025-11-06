import os

def recover_files(image_path, output_folder):
    signatures = {
        "jpg": (b"\xFF\xD8\xFF", b"\xFF\xD9"),
        "png": (b"\x89PNG\r\n\x1a\n", b"IEND\xaeB`\x82"),
        "pdf": (b"%PDF-", b"%%EOF")
    }

    with open(image_path, "rb") as f:
        data = f.read()

    os.makedirs(output_folder, exist_ok=True)
    recovered = 0

    for ext, (header, footer) in signatures.items():
        start = 0
        while True:
            start = data.find(header, start)
            if start == -1:
                break
            end = data.find(footer, start)
            if end == -1:
                break
            end += len(footer)
            file_data = data[start:end]
            recovered += 1
            out_name = os.path.join(output_folder, f"recovered_{recovered}.{ext}")
            with open(out_name, "wb") as out_file:
                out_file.write(file_data)
            print(f"[+] Recovered file: {out_name}")
            start = end

    print(f"\nTotal files recovered: {recovered}")


if __name__ == "__main__":
    image_file = input("Enter disk image or file path: ")
    output_dir = "recovered_files"
    recover_files(image_file, output_dir)


# cp pic.jpg test.img