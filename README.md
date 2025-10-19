# Coverless Image Steganography: Semantic Hashing and Error-Correction for Secure Communication


## **Abstract**
The growth of digital communication has increased the need for secure and undetectable data transmission. Coverless image steganography addresses this by conveying information without altering pixel values, avoiding visual or statistical detection. This paper proposes a semantic-driven framework that combines VGG16 feature extraction, random projection hashing, and Hamming error correction, mapping message bits to semantically similar images instead of modifying content. Experiments on the USC-SIPI dataset show perfect imperceptibility (PSNR > 40 dB, SSIM = 1.0) and identical cover–stego histograms. While direct retrieval drops below 35%, incorporating error correction achieves 100% message recovery, reducing BER from 0.55 to 0.10. The results demonstrate a robust, non-intrusive, and reliable approach for secure communication. 


## **Project Structure**
```
Main Folder/
├── Steganography.py                    # Main algorithm script
├── encoded_hashes.npy                  # Encoded semantic hash database
├── Images/                             # Input dataset (cover images)
│   ├── Baboon.png ... Tiger.jpg
├── Outputs/                            # Results and visualizations
│   ├── Stego Image.png
│   ├── Stegonography Images 3x3.png
│   ├── Hash Binary Screenshot.png
│   └── Histogram <image>.png
```


## **Setup Instructions**

### **1. Prerequisites**
- Python 3.8 or later  
- Recommended environment: VS Code and venv  

### **2. Install Dependencies**
``` bash
  pip install numpy opencv-python scikit-image matplotlib tensorflow keras
```

### **3. Clone or Extract Repository**
```bash
git clone https://github.com/HillolDas2002/Coverless-Image-Steganography-Semantic-Hashing-and-Error-Correction-for-Secure-Communication.git
cd Coverless-Image-Steganography-Semantic-Hashing-and-Error-Correction-for-Secure-Communication
```
Or simply extract the ZIP and open the folder in your IDE.


## **Algorithm Description**
    Algorithm Encoding_and_Decoding (M, I):
    Input: Secret message M, Reference images I
    Output: Stego image S, Recovered message M_hat

    - Step 1: Extract semantic features
    F = Extract_Features (I)

    - Step 2: Generate binary hashes
    H = Generate_Hash (F, HASH_SIZE, SEED)

    - Step 3: Encode message with Hamming ECC
    E = Encode_Message (M)

    - Step 4: Embed message into reference images
    S, segments = Embed_Message (E, H, I)

    - Save stego image S
    Save(S)

    - Step 5: Decode from saved hashes
    M_hat = Decode_Message ()

    - Step 6: Quality analysis
    For each pair (Ik, Sk ) in I and S:
        Compute PSNR, SSIM, BER
        Report results
    Return S, M_hat


## **Usage Example**

### **1. Run the Main Script**
```bash
python Steganography.py
```

### **2. Input / Output**
- Input folder: `Images/` (contains the cover image set)  
- Output folder: `Outputs/`  
- Saved files include:
  - Semantic hash visualizations  
  - Binary hash mappings  
  - 3×3 grid comparisons of original vs stego images


## **Academic Reference**
**Title:** Coverless Image Steganography: Semantic Hashing and Error-Correction for Secure Communication  
**Authors:** Soham Neogy, Hillol Das, Biswarup Das, Abir Sarkar, Sumit Jana, Dr. Abhrendu Bhattacharya*  
**Corresponding Author:** Dr. Abhrendu Bhattacharya  
**Year:** 2025  
**DOI:** 10.5281/zenodo.17391613 (https://doi.org/10.5281/zenodo.17391613)  


## **Citation:**
  Author       = {Soham Neogy}, {Hillol Das}, {Biswarup Das}, {Abir Sarkar}, {Sumit Jana}, {Dr. Abhrendu Bhattacharya}  
  Title        = {Coverless Image Steganography using Semantic Hashing and Error-Correction for Secure Communication}  
  Year         = {2025}  
  Publisher    = {Zenodo}  
  DOI          = {10.5281/zenodo.17391613}  
  URL          = {https://doi.org/10.5281/zenodo.17391613}  
