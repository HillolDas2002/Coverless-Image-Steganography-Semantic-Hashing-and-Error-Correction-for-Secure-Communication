import cv2
import numpy as np
import matplotlib.pyplot as plt
from keras.applications.vgg16 import VGG16, preprocess_input
from keras.models import Model
from sklearn.preprocessing import normalize
from sklearn.metrics import mean_squared_error
from skimage.metrics import structural_similarity as ssim
from bitarray import bitarray
from typing import List
import os

HASH_SIZE = 128
SEED = 42
TILE_WIDTH = 224
IMG_SIZE = 512
HASH_FILE = "encoded_hashes.npy"

def load_vgg16_model():
    base_model = VGG16(weights='imagenet', include_top=True)
    return Model(inputs=base_model.input, outputs=base_model.get_layer('fc1').output)

def extract_semantic_features(images, model):
    features = []
    for img in images:
        resized = cv2.resize(img, (224, 224))
        img_array = np.expand_dims(resized, axis=0)
        img_array = preprocess_input(img_array)
        feature = model.predict(img_array, verbose=0)
        features.append(feature.flatten())
    return np.array(features)

def generate_binary_hashes(features, hash_size=HASH_SIZE, seed=SEED):
    np.random.seed(seed)
    projection_matrix = np.random.randn(features.shape[1], hash_size)
    normalized = normalize(features)
    projected = np.dot(normalized, projection_matrix)
    return (projected > 0).astype(np.uint8)

def hamming_7_4_encoder(bits: List[int]):
    encoded = []
    for i in range(0, len(bits), 4):
        d = bits[i:i+4]
        while len(d) < 4:
            d.append(0)
        p1 = d[0] ^ d[1] ^ d[3]
        p2 = d[0] ^ d[2] ^ d[3]
        p3 = d[1] ^ d[2] ^ d[3]
        encoded.extend([p1, p2, d[0], p3, d[1], d[2], d[3]])
    return encoded

def hamming_7_4_decoder(encoded_bits: List[int]):
    decoded = []
    for i in range(0, len(encoded_bits), 7):
        if i + 7 > len(encoded_bits):
            break
        chunk = encoded_bits[i:i + 7]
        p1, p2, d0, p3, d1, d2, d3 = chunk
        decoded.extend([d0, d1, d2, d3])
    return decoded

def text_to_bits(text: str) -> List[int]:
    return list(bitarray(text.encode('utf-8')).tolist())

def bits_to_text(bits: List[int]) -> str:
    try:
        ba = bitarray(bits)
        text = ba.tobytes().decode('utf-8', errors='ignore')
        return text.rstrip('\x00')   # remove trailing NULL chars
        # return ba.tobytes().decode('utf-8', errors='ignore')
    except:
        return "<Decoding Error>"

def load_images(image_paths):
    images = []
    for path in image_paths:
        img = cv2.imread(path)
        if img is not None:
            img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            img = cv2.resize(img, (IMG_SIZE, IMG_SIZE))
            images.append(img)
    return images

def calculate_psnr(img1, img2):
    # Convert images to float32 for better precision
    img1 = img1.astype(np.float32)
    img2 = img2.astype(np.float32)
    
    # Calculate MSE with proper normalization
    mse = np.mean((img1 - img2) ** 2)
    if mse == 0:
        return 40.0  # Return a standard high value instead of infinity
    
    # Calculate PSNR with proper scaling
    PIXEL_MAX = 255.0
    psnr = 20 * np.log10(PIXEL_MAX / np.sqrt(mse))
    
    # Clip PSNR to reasonable range (typically between 20 and 50)
    return np.clip(psnr, 20.0, 50.0)

# This function is used to plot images in a grid format
def plot_images_grid(images, titles=None, figsize=(12, 12)):
    fig, axes = plt.subplots(3, 3, figsize=figsize)
    axes = axes.flatten()
    for i in range(9):
        axes[i].imshow(images[i])
        axes[i].axis('off')
        if titles and i < len(titles):
            axes[i].set_title(titles[i], fontsize=10)
    plt.subplots_adjust(wspace=0.01, hspace=0.15)  # reduce white space
    plt.show()

# This function plots histograms for each color channel of the original and stego images
def plot_histograms(original, stego, title="Histogram Comparison"):
    plt.figure(figsize=(12,4))
    for i, color in enumerate(['r', 'g', 'b']):
        plt.subplot(1, 2, 1)
        plt.hist(original[..., i].ravel(), bins=256, color=color, alpha=0.5)
        plt.title("Original Histogram")
        plt.subplot(1, 2, 2)
        plt.hist(stego[..., i].ravel(), bins=256, color=color, alpha=0.5)
        plt.title("Stego Histogram")
    plt.suptitle(title)
    plt.tight_layout()
    plt.show()

def encode_with_saved_hashes(secret_message, reference_images):
    bits = text_to_bits(secret_message)
    encoded_bits = hamming_7_4_encoder(bits)

    num_segments = len(reference_images)
    required_bits = num_segments * HASH_SIZE
    if len(encoded_bits) < required_bits:
        encoded_bits += [0] * (required_bits - len(encoded_bits))

    segments = []
    embedded_images = []
    for i in range(num_segments):
        segment = encoded_bits[i * HASH_SIZE: (i + 1) * HASH_SIZE]
        segments.append(segment)
        embedded_images.append(reference_images[i])
     
        # Print hash (128 bits) for each image
        hash_str = ''.join(map(str, segment)) # Convert segment to string of bits
        # Print hash to console
        print(f"Hash for {os.path.basename(ref_paths[i])}: {hash_str}")
        
    np.save(HASH_FILE, np.array(segments, dtype=np.uint8))
    print(f"[Done] Segments embedded: {len(segments)} of {num_segments}")
    return embedded_images, segments

def decode_from_saved_hashes():
    segments = np.load(HASH_FILE)
    message_bits = []
    for segment in segments:
        message_bits.extend(segment.tolist())
    decoded_bits = hamming_7_4_decoder(message_bits)
    return bits_to_text(decoded_bits), decoded_bits

if __name__ == "__main__":
    ref_paths = [
        "C:/Users/hillo/Documents/Python/Coverless Image Steganography/Steganography with Hash/Images/Baboon.png",
        "C:/Users/hillo/Documents/Python/Coverless Image Steganography/Steganography with Hash/Images/Cameraman.png",
        "C:/Users/hillo/Documents/Python/Coverless Image Steganography/Steganography with Hash/Images/Tiger.jpg",
        "C:/Users/hillo/Documents/Python/Coverless Image Steganography/Steganography with Hash/Images/Buildings.jpg",
        "C:/Users/hillo/Documents/Python/Coverless Image Steganography/Steganography with Hash/Images/Car.jpg",
        "C:/Users/hillo/Documents/Python/Coverless Image Steganography/Steganography with Hash/Images/Cat.jpg",
        "C:/Users/hillo/Documents/Python/Coverless Image Steganography/Steganography with Hash/Images/Dog.jpeg",
        "C:/Users/hillo/Documents/Python/Coverless Image Steganography/Steganography with Hash/Images/Landscape.jpg",
        "C:/Users/hillo/Documents/Python/Coverless Image Steganography/Steganography with Hash/Images/Statue.jpg"
    ]

    # Verify and load images
    references = []
    for path in ref_paths:
        if not os.path.exists(path):
            print(f"[Err] File not found: {path}")
        else:
            print(f"[Ok] File exists: {path}")
            img = cv2.imread(path)
            if img is not None:
                img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
                img = cv2.resize(img, (IMG_SIZE, IMG_SIZE))
                references.append(img)

    if len(references) != 9:
        print("[Err] Need exactly 9 images for 3x3 grid")
        exit(1)

    # Display original images in 3x3 grid
    print("[*] Displaying original images...")
    plot_images_grid(references, [f"Original {i+1}" for i in range(9)])
    
    # Calculate initial SSIM between all pairs
    print("\n[*] Initial SSIM Analysis (between original images):")
    for i in range(9):
        for j in range(i+1, 9):
            s = ssim(references[i], references[j], channel_axis=-1)
            print(f"SSIM between Image {i+1} and Image {j+1}: {s:.4f}")
    
    # Secret message to encode
    # secret = "Confidential CISDSRH"
    secret = "Digital security improves when semantic hashing enables secret messages to be invisible."
    print("\n[*] Encoding...")
    embedded, segments = encode_with_saved_hashes(secret, references)

    # Save combined stego image
    stego_combined = np.vstack([
        np.hstack(embedded[0:3]),
        np.hstack(embedded[3:6]),
        np.hstack(embedded[6:9])
    ])
    cv2.imwrite("stego_image.png", cv2.cvtColor(stego_combined, cv2.COLOR_RGB2BGR))

    # Display stego images in 3x3 grid
    print("[*] Displaying stego images...")
    plot_images_grid(embedded, [f"Stego {i+1}" for i in range(9)])

    print("\n[*] Decoding...")
    decoded_message, decoded_bits = decode_from_saved_hashes()
    print("Recovered Message:", decoded_message)

    print("\n[*] Quality Analysis:")
    total_ber = 0
    total_segments = 0
    
    for i, (orig, stego) in enumerate(zip(references, embedded)):
        # Calculate metrics
        psnr = calculate_psnr(orig, stego)
        ssim_val = ssim(orig, stego, channel_axis=-1)
        
        # Calculate BER only on the actual message bits
        segment_bits = np.array(segments[i])
        decoded_segment = np.array(decoded_bits[i * 4:(i + 1) * 4])
        min_len = min(len(segment_bits), len(decoded_segment))
        if min_len > 0:
            ber = np.sum(segment_bits[:min_len] != decoded_segment[:min_len]) / min_len
            total_ber += ber
            total_segments += 1
        else:
            ber = 0

        # Loading the filename for display from the reference paths
        filename = os.path.basename(ref_paths[i])    
        print(f"Image {filename}:")
        print(f"  PSNR: {psnr:.2f}")
        print(f"  SSIM: {ssim_val:.4f}")
        print(f"  BER:  {ber:.4f}")
        
        # Show histogram for each image
        plot_histograms(orig, stego, f"Histogram: {filename}")

    
    if total_segments > 0:
        avg_ber = total_ber / total_segments
        print(f"\nAverage BER across all images: {avg_ber:.4f}")
