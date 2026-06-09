"""
upload_model.py
Upload file model VGG-16 (.keras) ke Hugging Face Space yang SUDAH ADA.
File besar otomatis di-upload via LFS oleh huggingface_hub.

CARA PAKAI:
1. Letakkan berkas ini di FOLDER ROOT project (sejajar dengan folder models/).
2. Pastikan file model ada di:  models/vgg16_lung_cancer.keras
3. Jalankan:  python upload_model.py
   (token sudah tersimpan dari deploy sebelumnya, tidak perlu login ulang)
"""

from huggingface_hub import HfApi
from pathlib import Path

REPO_ID = "Suizen/Pulmoscan-deploy"
LOCAL_FILE = "models/vgg16_lung_cancer.keras"
PATH_IN_REPO = "models/vgg16_lung_cancer.keras"

# Pengecekan dasar
local = Path(LOCAL_FILE)
if not local.exists():
    raise SystemExit(
        f"File tidak ditemukan: {LOCAL_FILE}\n"
        f"Pastikan kamu menjalankan skrip ini dari folder root project."
    )

size_mb = local.stat().st_size / (1024 * 1024)
print(f"Akan meng-upload: {LOCAL_FILE}  ({size_mb:.1f} MB)")
print(f"Tujuan: {REPO_ID} / {PATH_IN_REPO}")
print("Mengunggah... (sekitar 5-10 menit tergantung kecepatan internet)\n")

api = HfApi()
api.upload_file(
    path_or_fileobj=LOCAL_FILE,
    path_in_repo=PATH_IN_REPO,
    repo_id=REPO_ID,
    repo_type="space",
    commit_message="Add VGG-16 model file",
)

print("\nSelesai! Hugging Face akan otomatis me-rebuild Space.")
print(f"Pantau status di:  https://huggingface.co/spaces/{REPO_ID}")
print("Tunggu sampai status 'Running' (hijau), lalu refresh App.")
