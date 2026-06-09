"""
deploy_hf.py
Membuat Hugging Face Space (tipe Docker) dan meng-upload seluruh project PulmoScan.

CARA PAKAI:
1. Letakkan berkas ini di FOLDER ROOT project (sejajar dengan folder app/, models/, dan Dockerfile).
2. Pastikan model ada di:  models/vgg16_lung_cancer.keras
3. Ubah USERNAME_HF di bawah menjadi username Hugging Face kamu.
4. Jalankan:  python deploy_hf.py
   (saat diminta token, tempel token "write" dari https://huggingface.co/settings/tokens)
"""

from huggingface_hub import HfApi, create_repo, login

# ====== UBAH BAGIAN INI ======
USERNAME_HF = "Suizen"          # <-- ganti dengan username HF kamu
SPACE_NAME  = "Pulmoscan-deploy"            # nama space (boleh diganti)
PRIVATE     = False                  # False = bisa diakses publik (disarankan agar dosen bisa membuka)
# ==============================

REPO_ID = f"{USERNAME_HF}/{SPACE_NAME}"

# 1. Login (akan meminta token bila belum login)
login()

# 2. Buat Space bertipe Docker (aman dijalankan ulang berkat exist_ok=True)
create_repo(
    REPO_ID,
    repo_type="space",
    space_sdk="docker",
    private=PRIVATE,
    exist_ok=True,
)
print(f"Space siap: {REPO_ID}")

# 3. Upload seluruh isi folder project ke Space
api = HfApi()
api.upload_folder(
    folder_path=".",
    repo_id=REPO_ID,
    repo_type="space",
    ignore_patterns=[
        ".venv/**", ".git/**", "**/__pycache__/**", "**/*.pyc",
        "README.md",          # biarkan README bawaan Space (berisi konfigurasi) tetap utuh
        "deploy_hf.py",       # tidak perlu ikut ter-upload
    ],
)

print("\nSelesai! Build akan berjalan otomatis. Pantau & buka aplikasimu di:")
print(f"  https://huggingface.co/spaces/{REPO_ID}")
