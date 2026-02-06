"""
Script to check and setup OCR dependencies for Windows
"""
import os
import sys
import subprocess
import urllib.request
import zipfile
import shutil

def check_tesseract():
    """Check if Tesseract is installed"""
    try:
        result = subprocess.run(['tesseract', '--version'], 
                              capture_output=True, text=True)
        print("✅ Tesseract is installed:")
        print(result.stdout.split('\n')[0])
        return True
    except FileNotFoundError:
        print("❌ Tesseract is NOT installed")
        return False

def check_poppler():
    """Check if Poppler is installed"""
    try:
        result = subprocess.run(['pdftoppm', '-v'], 
                              capture_output=True, text=True)
        print("✅ Poppler is installed")
        return True
    except FileNotFoundError:
        print("❌ Poppler is NOT installed")
        return False

def install_poppler():
    """Download and install Poppler for Windows"""
    print("\n📥 Downloading Poppler...")
    
    poppler_url = "https://github.com/oschwartz10612/poppler-windows/releases/download/v23.11.0-0/Release-23.11.0-0.zip"
    poppler_zip = "poppler.zip"
    poppler_dir = "poppler"
    
    try:
        # Download
        print("   Downloading from GitHub...")
        urllib.request.urlretrieve(poppler_url, poppler_zip)
        
        # Extract
        print("   Extracting...")
        with zipfile.ZipFile(poppler_zip, 'r') as zip_ref:
            zip_ref.extractall(poppler_dir)
        
        # Find bin directory
        bin_path = None
        for root, dirs, files in os.walk(poppler_dir):
            if 'pdftoppm.exe' in files:
                bin_path = root
                break
        
        if bin_path:
            abs_bin_path = os.path.abspath(bin_path)
            print(f"\n✅ Poppler installed to: {abs_bin_path}")
            print(f"\n⚠️  IMPORTANT: Add this to your PATH:")
            print(f"   {abs_bin_path}")
            
            # Clean up
            os.remove(poppler_zip)
            return abs_bin_path
        else:
            print("❌ Could not find Poppler binaries")
            return None
            
    except Exception as e:
        print(f"❌ Error installing Poppler: {e}")
        return None

def main():
    print("=" * 60)
    print("OCR Dependencies Checker for Windows")
    print("=" * 60)
    
    print("\n1. Checking Tesseract OCR...")
    tesseract_ok = check_tesseract()
    
    print("\n2. Checking Poppler...")
    poppler_ok = check_poppler()
    
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    
    if tesseract_ok and poppler_ok:
        print("✅ All dependencies are installed!")
        print("\nYou can now run: python ingest.py")
        return
    
    if not tesseract_ok:
        print("\n❌ Tesseract is missing")
        print("\nTo install Tesseract:")
        print("1. Download from: https://github.com/UB-Mannheim/tesseract/wiki")
        print("2. Run the installer (tesseract-ocr-w64-setup-5.3.3.20231005.exe)")
        print("3. During installation, note the installation path")
        print("4. Add to PATH or configure pytesseract")
        print("\nOR use the simpler PDF extraction:")
        print("   python ingest_simple.py")
    
    if not poppler_ok:
        print("\n❌ Poppler is missing")
        response = input("\nDo you want me to download and install Poppler? (y/n): ")
        if response.lower() == 'y':
            poppler_path = install_poppler()
            if poppler_path:
                print("\n✅ Poppler downloaded successfully!")
                print(f"\nNext steps:")
                print(f"1. Add this to your system PATH: {poppler_path}")
                print(f"2. Restart your terminal")
                print(f"3. Run: python ingest.py")
        else:
            print("\nManual installation:")
            print("1. Download: https://github.com/oschwartz10612/poppler-windows/releases/")
            print("2. Extract the ZIP file")
            print("3. Add the 'bin' folder to your PATH")
    
    print("\n" + "=" * 60)
    print("ALTERNATIVE: Use simple PDF extraction (no OCR needed)")
    print("=" * 60)
    print("Run: python ingest_simple.py")
    print("This is faster and doesn't require Tesseract or Poppler!")

if __name__ == "__main__":
    main()

