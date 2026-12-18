import os
import urllib.request
import sys

def download_file(url, filepath):
    if not os.path.exists(filepath):
        print(f"Downloading {os.path.basename(filepath)}...")
        try:
            urllib.request.urlretrieve(url, filepath)
            print(f"Successfully downloaded {os.path.basename(filepath)}")
        except Exception as e:
            print(f"Failed to download {os.path.basename(filepath)}: {e}")
            sys.exit(1)
    else:
        print(f"{os.path.basename(filepath)} already exists.")

def setup_models():
    models_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "models")
    if not os.path.exists(models_dir):
        os.makedirs(models_dir)

    # MobileNet SSD v2 configurations
    prototxt_url = "https://raw.githubusercontent.com/chuanqi305/MobileNet-SSD/master/voc/MobileNetSSD_deploy.prototxt"
    caffemodel_url = "https://raw.githubusercontent.com/TheNsBhasin/DNN_Object_Detection/master/MobileNetSSD_deploy.caffemodel"

    prototxt_path = os.path.join(models_dir, "MobileNetSSD_deploy.prototxt")
    caffemodel_path = os.path.join(models_dir, "MobileNetSSD_deploy.caffemodel")

    download_file(prototxt_url, prototxt_path)
    download_file(caffemodel_url, caffemodel_path)

if __name__ == "__main__":
    setup_models()
