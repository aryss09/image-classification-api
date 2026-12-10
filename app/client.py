
import requests

url = "http://127.0.0.1:8000/predict"

image_path = "dog.jpg"

with open(image_path, "rb") as image:

    files = {
        "file": (
            "dog.jpg",
            image,
            "image/jpeg"
        )
    }

    response = requests.post(
        url,
        files=files
    )

if response.status_code == 200:

    result = response.json()

    print("\nHASIL KLASIFIKASI")
    print("=================")

    print("Filename:", result["filename"])
    print("Model:", result["model"])

    for prediction in result["predictions"]:

        print(
            f'{prediction["label"]}: '
            f'{prediction["confidence"]}%'
        )

else:

    print("Error:", response.text)
