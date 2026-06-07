# Models

Place your trained VGG-16 model here as:

```
vgg16_lung_cancer.keras
```

The file is intentionally **not** committed to Git (see `.gitignore`)
because Keras model files are large binaries. Options for sharing it
with teammates:

- **Git LFS** — `git lfs track "*.keras"`
- **GitHub Releases** — attach the file as a release asset
- **Cloud storage** — Google Drive / Hugging Face Hub link in the README

To point the app at a different location, set the `MODEL_PATH`
environment variable:

```bash
export MODEL_PATH=/absolute/path/to/your_model.keras
```

## Expected model contract

- **Input:** RGB image, 224×224, pixel values scaled to `[0, 1]`
- **Output:** vector of 4 values, one per class, in this order:
  1. Adenocarcinoma
  2. Large Cell Carcinoma
  3. Normal
  4. Squamous Cell Carcinoma

The service applies softmax automatically if the model returns raw logits.
