
import torch
from torchvision.models import (
    mobilenet_v2,
    MobileNet_V2_Weights
)

class ImageClassifier:

    def __init__(self):

        # Menentukan perangkat komputasi
        self.device = torch.device(
            "cuda" if torch.cuda.is_available()
            else "cpu"
        )

        # Memuat pretrained MobileNetV2
        self.weights = MobileNet_V2_Weights.DEFAULT

        self.model = mobilenet_v2(
            weights=self.weights
        )

        # Mengatur model ke mode evaluasi
        self.model.eval()

        # Memindahkan model ke perangkat
        self.model.to(self.device)

        # Preprocessing sesuai bobot pretrained
        self.preprocess = self.weights.transforms()

        # Mengambil daftar label ImageNet
        self.categories = self.weights.meta["categories"]

        print("Model MobileNetV2 berhasil dimuat")
        print(f"Device: {self.device}")
        print(f"Jumlah kelas: {len(self.categories)}")

    def predict(self, image):

        # Preprocessing gambar
        input_tensor = self.preprocess(image)

        # Menambahkan batch dimension
        input_batch = input_tensor.unsqueeze(0)

        # Memindahkan tensor ke perangkat
        input_batch = input_batch.to(self.device)

        # Melakukan inference
        with torch.inference_mode():

            outputs = self.model(input_batch)

            # Mengubah logits menjadi probabilitas
            probabilities = torch.softmax(
                outputs[0], dim=0
            )

            # Mengambil 5 prediksi tertinggi
            top_prob, top_indices = torch.topk(
                probabilities, 5
            )

        # Menyusun hasil klasifikasi
        predictions = []

        for probability, index in zip(
            top_prob, top_indices
        ):

            predictions.append({
                "class_id": int(index.item()),
                "label": self.categories[index.item()],
                "confidence": round(
                    probability.item() * 100, 2
                )
            })

        return predictions
