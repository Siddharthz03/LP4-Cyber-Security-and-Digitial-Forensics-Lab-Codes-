import os
from PIL import Image, ImageChops, ImageEnhance, ImageStat, ImageDraw
import matplotlib.pyplot as plt

# === Utility Functions ===
def ensure_dir(directory="results"):
    if not os.path.exists(directory):
        os.makedirs(directory)
    return directory

def perform_ela(image_path, quality=90):
    """Perform Error Level Analysis on a given image."""
    temp_path = "temp_ela.jpg"
    image = Image.open(image_path).convert("RGB")
    image.save(temp_path, "JPEG", quality=quality)
    recompressed = Image.open(temp_path)
    ela_image = ImageChops.difference(image, recompressed)
    extrema = ela_image.getextrema()
    scale = max([ex[1] for ex in extrema])
    if scale == 0:
        scale = 1
    ela_image = ImageEnhance.Brightness(ela_image).enhance(255.0 / scale)
    return ela_image

def mean_difference(img):
    """Return mean pixel intensity difference."""
    stat = ImageStat.Stat(img)
    return sum(stat.mean) / len(stat.mean)

def highlight_tampering(ela_img, threshold=30):
    """Highlight regions where ELA values exceed threshold."""
    gray = ela_img.convert("L")
    draw = ImageDraw.Draw(ela_img)
    pixels = gray.load()
    width, height = gray.size
    for x in range(0, width, 10):
        for y in range(0, height, 10):
            if pixels[x, y] > threshold:
                draw.rectangle([x, y, x+10, y+10], outline="red", width=1)
    return ela_img

# === Core Detection Function ===
def detect_tampering(original_path, tampered_path):
    output_dir = ensure_dir()

    # Perform ELA
    ela_original = perform_ela(original_path)
    ela_tampered = perform_ela(tampered_path)

    # Save ELA results
    ela_original.save(f"{output_dir}/ELA_original.jpeg")
    ela_tampered.save(f"{output_dir}/ELA_tampered.jpeg")

    # Compute mean differences
    diff_orig = mean_difference(ela_original)
    diff_tamp = mean_difference(ela_tampered)

    print("\n=== Digital Image Forensics — Tampering Detection ===")
    print(f"[+] Original Mean Difference: {diff_orig:.2f}")
    print(f"[+] Tampered Mean Difference: {diff_tamp:.2f}")

    # Highlight potential tampering
    highlighted_orig = highlight_tampering(ela_original.copy())
    highlighted_tamp = highlight_tampering(ela_tampered.copy())
    highlighted_orig.save(f"{output_dir}/highlighted_original.jpeg")
    highlighted_tamp.save(f"{output_dir}/highlighted_tampered.jpeg")

    # Display results in one comparison figure
    fig, axs = plt.subplots(2, 3, figsize=(12, 6))
    fig.suptitle("Digital Image Forensics — ELA Tampering Detection", fontsize=14, fontweight="bold")

    axs[0, 0].imshow(Image.open(original_path)); axs[0, 0].set_title("Original Image")
    axs[0, 1].imshow(ela_original); axs[0, 1].set_title("ELA (Original)")
    axs[0, 2].imshow(Image.open(tampered_path)); axs[0, 2].set_title("Tampered Image")
    axs[1, 0].imshow(ela_tampered); axs[1, 0].set_title("ELA (Tampered)")
    axs[1, 1].imshow(highlighted_tamp); axs[1, 1].set_title("Highlighted Tampering")
    for ax in axs.flat:
        ax.axis("off")
    plt.tight_layout()
    plt.savefig(f"{output_dir}/comparison_result.jpeg")
    plt.show()

    # Interpretation
    print("\n📊 Interpretation:")
    if abs(diff_tamp - diff_orig) > 5:
        print("[🚨] Significant tampering detected!")
    else:
        print("[✅] Both images appear consistent (no major tampering).")

    print("\n=== Analysis Complete ===")

# === Run the detection ===
if __name__ == "__main__":
    detect_tampering("original.jpg", "tampered.jpg")
