"""Test para verificar que las imágenes se cargan correctamente"""
import os
import gradio as gr

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DIAGRAMS_DIR = os.path.join(BASE_DIR, "diagrams")

print(f"BASE_DIR: {BASE_DIR}")
print(f"DIAGRAMS_DIR: {DIAGRAMS_DIR}")
print(f"\nVerificando imágenes:")

for i in range(1, 7):
    files = [
        "1-reactive.png",
        "2-deliberative.png",
        "3-plan-execute.png",
        "4-tools.png",
        "5-reflective.png",
        "6-multiagent.png"
    ]

for img in files:
    path = os.path.join(DIAGRAMS_DIR, img)
    exists = os.path.exists(path)
    size = os.path.getsize(path) if exists else 0
    print(f"  {img}: {'✓' if exists else '✗'} ({size} bytes)")

# Test simple de Gradio
with gr.Blocks() as demo:
    gr.Markdown("# Test de Imágenes")

    for i, img in enumerate(files, 1):
        with gr.Tab(f"Diagrama {i}"):
            gr.Image(os.path.join(DIAGRAMS_DIR, img), label=f"Patrón {i}", show_label=True)

print("\n🚀 Lanzando interfaz de prueba...")
demo.launch(share=False)
