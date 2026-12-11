// Photo evidence helpers: browser resize and pure result-message rules.
import { ApiError } from "./api";
import type { PhotoMessageKey } from "./ui-messages";

export const MAX_PHOTOS = 3;
export const MAX_SIDE = 1600;
export const JPEG_QUALITY = 0.85;

/** Target size keeping aspect ratio, long side at most MAX_SIDE. */
export function fitSize(w: number, h: number, max = MAX_SIDE) {
  const scale = Math.min(1, max / Math.max(w, h));
  return { width: Math.round(w * scale), height: Math.round(h * scale) };
}

/** Message for a failed upload; null means a network problem (try again later). */
export function photoErrorKey(error: unknown): PhotoMessageKey | null {
  if (error instanceof ApiError) {
    if (error.kind === "network") return null;
    if (error.status === 413) return "photoTooLarge";
    if (error.status === 409) return "photoLimit";
    return "photoFailed";
  }
  return "photoFailed";
}

/** Redraws the image on a canvas (≤1600px) and exports JPEG at 0.85. Browser only. */
export async function resizePhoto(file: Blob): Promise<Blob> {
  const bitmap = await createImageBitmap(file);
  const { width, height } = fitSize(bitmap.width, bitmap.height);
  const canvas = document.createElement("canvas");
  canvas.width = width; canvas.height = height;
  const ctx = canvas.getContext("2d");
  if (!ctx) throw new Error("Canvas unavailable");
  ctx.drawImage(bitmap, 0, 0, width, height);
  bitmap.close();
  return new Promise((resolve, reject) => canvas.toBlob((b) => (b ? resolve(b) : reject(new Error("Export failed"))), "image/jpeg", JPEG_QUALITY));
}
