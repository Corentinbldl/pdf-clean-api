import fitz
import cv2
import numpy as np
import argparse


def enhance_image(img_bgr):
    gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)

    denoised = cv2.fastNlMeansDenoising(gray, None, h=8)

    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    contrast = clahe.apply(denoised)

    blur = cv2.GaussianBlur(contrast, (0, 0), sigmaX=1.0)
    sharpened = cv2.addWeighted(contrast, 1.5, blur, -0.5, 0)

    norm = cv2.normalize(sharpened, None, 0, 255, cv2.NORM_MINMAX)

    _, final = cv2.threshold(norm, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

    return final


def render_page(page, dpi):
    zoom = dpi / 72
    mat = fitz.Matrix(zoom, zoom)
    pix = page.get_pixmap(matrix=mat, alpha=False)

    img = np.frombuffer(pix.samples, dtype=np.uint8)
    img = img.reshape(pix.height, pix.width, pix.n)

    return cv2.cvtColor(img, cv2.COLOR_RGB2BGR)


def improve_pdf(input_pdf, output_pdf, dpi=300):
    src = fitz.open(input_pdf)
    out = fitz.open()

    for i, page in enumerate(src):
        print(f"Traitement page {i + 1}/{len(src)}")

        img = render_page(page, dpi)
        enhanced = enhance_image(img)

        # PNG en mémoire, plus fiable que JPEG/PIL
        success, buffer = cv2.imencode(".png", enhanced)
        if not success:
            raise RuntimeError("Erreur lors de l'encodage de l'image")

        img_bytes = buffer.tobytes()

        new_page = out.new_page(width=page.rect.width, height=page.rect.height)
        rect = fitz.Rect(0, 0, page.rect.width, page.rect.height)

        new_page.insert_image(rect, stream=img_bytes)

    out.save(output_pdf, garbage=4, deflate=True)
    out.close()
    src.close()

    print(f"PDF amélioré sauvegardé : {output_pdf}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("input_pdf")
    parser.add_argument("output_pdf")
    parser.add_argument("--dpi", type=int, default=300)

    args = parser.parse_args()

    improve_pdf(args.input_pdf, args.output_pdf, args.dpi)