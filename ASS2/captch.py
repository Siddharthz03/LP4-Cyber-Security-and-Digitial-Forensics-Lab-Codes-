from captcha.image import ImageCaptcha
import os


def get_captcha_text():
    captcha_text = input("Enter the text you want to generate CAPTCHA for: ")
    return captcha_text


def generate_captcha_image(captcha_text):
    image = ImageCaptcha(width=280, height=90)
    file_name = "captcha_image.png"
    image.write(captcha_text, file_name)
    print(f"CAPTCHA image generated successfully: {file_name}")

    
    os.system(f"open {file_name}")


def verify_captcha(original_text):
    user_input = input("Enter the CAPTCHA text shown in the image: ")
    if user_input == original_text:
        print("✅ Verification Successful — You are human!")
    else:
        print("❌ Verification Failed — Try again.")


if __name__ == "__main__":
    print("=== CAPTCHA GENERATION AND VERIFICATION SYSTEM ===")
    captcha_text = get_captcha_text()
    print(f"[DEBUG] CAPTCHA text entered by user: {captcha_text}") 
    generate_captcha_image(captcha_text)
    verify_captcha(captcha_text)