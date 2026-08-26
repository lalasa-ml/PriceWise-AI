"use client";

import { useState, useRef } from "react";

interface Props {
  onImageSelected: (url: string, file: File) => void;
}

export default function ImageUploader({ onImageSelected }: Props) {
  const [preview, setPreview] = useState<string | null>(null);
  const [dragging, setDragging] = useState(false);
  const inputRef = useRef<HTMLInputElement>(null);

  function handleFile(file: File) {
    const allowedTypes = [
    "image/jpeg",
    "image/png",
    "image/webp",
    ];

    if (!allowedTypes.includes(file.type)) {
      alert("Only JPEG, PNG and WebP images are supported.");
      return;
    }
    if (file.size > 10 * 1024 * 1024) {
      alert("Image must be under 10 MB.");
      return;
    }

    const url = URL.createObjectURL(file);
    console.log("Selected Image:");
    console.log(file.name);
    console.log(file.type);
    console.log(file.size);
    setPreview(url);
    onImageSelected(url, file);
  }

  function handleDrop(e: React.DragEvent) {
    e.preventDefault();
    setDragging(false);
    const file = e.dataTransfer.files[0];
    if (file) handleFile(file);
  }

  return (
    <div>
      {!preview ? (
        <div
          onDragOver={(e) => { e.preventDefault(); setDragging(true); }}
          onDragLeave={() => setDragging(false)}
          onDrop={handleDrop}
          onClick={() => inputRef.current?.click()}
          className={`border-2 border-dashed rounded-xl p-10 text-center cursor-pointer transition-colors ${
            dragging
              ? "border-brand-500 bg-brand-50"
              : "border-gray-300 hover:border-brand-400 bg-gray-50"
          }`}
        >
          <div className="text-4xl mb-3">📷</div>
          <p className="text-sm font-medium text-gray-700">
            Drag & drop a product photo
          </p>
          <p className="text-xs text-gray-400 mt-1">
            or click to browse — JPEG, PNG, WebP up to 10 MB
          </p>
          <input
            ref={inputRef}
            type="file"
            accept="image/jpeg,image/png,image/webp"
            className="hidden"
            onChange={(e) => {
              const file = e.target.files?.[0];
              if (file) handleFile(file);
            }}
          />
        </div>
      ) : (
        <div className="relative rounded-xl overflow-hidden border border-gray-200">
          <img
            src={preview}
            alt="Product preview"
            className="w-full max-h-64 object-cover"
          />
          <button
            onClick={() => {
              setPreview(null);
              if (inputRef.current) inputRef.current.value = "";
            }}
            className="absolute top-2 right-2 bg-black/50 hover:bg-black/70 text-white rounded-full px-3 py-1 text-xs transition-colors"
          >
            Remove
          </button>
        </div>
      )}
    </div>
  );
}