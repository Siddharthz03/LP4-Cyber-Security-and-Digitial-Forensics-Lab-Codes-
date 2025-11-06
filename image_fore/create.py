from PIL import Image, ImageDraw, ImageEnhance

def create_tampered_image(input_path, output_path):
    # Open the original image
    img = Image.open(input_path).convert("RGB")

    
    draw = ImageDraw.Draw(img)
    draw.rectangle((150, 100, 300, 250), fill="white")
    draw.rectangle((400, 200, 550, 350), fill="gray")

    
    enhancer = ImageEnhance.Brightness(img)
    tampered_img = enhancer.enhance(1.3)

    
    tampered_img.save(output_path, "JPEG", quality=90)
    print(f"[+] Created visibly tampered image: {output_path}")

if __name__ == "__main__":
    create_tampered_image("original.jpg", "tampered.jpg")
