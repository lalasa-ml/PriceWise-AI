"use client";

import { useState } from "react";

const CATEGORIES = [
  { value: "electronics", label: "Electronics" },
  { value: "clothing_apparel", label: "Clothing & Apparel" },
  { value: "home_garden", label: "Home & Garden" },
  { value: "food_beverage", label: "Food & Beverage" },
  { value: "beauty_personal_care", label: "Beauty & Personal Care" },
  { value: "sports_outdoors", label: "Sports & Outdoors" },
  { value: "toys_games", label: "Toys & Games" },
  { value: "books_media", label: "Books & Media" },
  { value: "handmade_crafts", label: "Handmade & Crafts" },
  { value: "jewelry_accessories", label: "Jewelry & Accessories" },
  { value: "art_collectibles", label: "Art & Collectibles" },
  { value: "pet_supplies", label: "Pet Supplies" },
  { value: "health_wellness", label: "Health & Wellness" },
  { value: "office_supplies", label: "Office Supplies" },
  { value: "other", label: "Other" },
];

interface FormData {
  product_name: string;
  category: string;
  description: string;
  cost_price: string;
}

interface Props {
  initialData?: Partial<FormData>;
  onSubmit: (data: FormData) => void;
  loading: boolean;
}

export default function ProductForm({ initialData, onSubmit, loading }: Props) {
  const [form, setForm] = useState<FormData>({
    product_name: initialData?.product_name || "",
    category: initialData?.category || "",
    description: initialData?.description || "",
    cost_price: initialData?.cost_price || "",
  });

  function handleChange(
    e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement | HTMLTextAreaElement>
  ) {
    setForm((prev) => ({ ...prev, [e.target.name]: e.target.value }));
  }

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    onSubmit(form);
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-5">
      {/* Product Name */}
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1.5">
          Product name <span className="text-red-500">*</span>
        </label>
        <input
          type="text"
          name="product_name"
          required
          value={form.product_name}
          onChange={handleChange}
          placeholder="e.g. Handmade Soy Candle"
          className="w-full border border-gray-300 rounded-lg px-3 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-brand-500 focus:border-transparent"
        />
      </div>

      {/* Category */}
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1.5">
          Category <span className="text-red-500">*</span>
        </label>
        <select
          name="category"
          required
          value={form.category}
          onChange={handleChange}
          className="w-full border border-gray-300 rounded-lg px-3 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-brand-500 focus:border-transparent bg-white"
        >
          <option value="">Select a category…</option>
          {CATEGORIES.map((c) => (
            <option key={c.value} value={c.value}>
              {c.label}
            </option>
          ))}
        </select>
      </div>

      {/* Description */}
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1.5">
          Description{" "}
          <span className="text-gray-400 font-normal">(optional)</span>
        </label>
        <textarea
          name="description"
          value={form.description}
          onChange={handleChange}
          rows={3}
          placeholder="Brief description of the product…"
          className="w-full border border-gray-300 rounded-lg px-3 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-brand-500 focus:border-transparent resize-none"
        />
      </div>

      {/* Cost Price */}
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1.5">
          Your cost price (₹){" "}
          <span className="text-gray-400 font-normal">
            (optional — improves recommendation)
          </span>
        </label>
        <input
          type="number"
          name="cost_price"
          value={form.cost_price}
          onChange={handleChange}
          min="0"
          step="0.01"
          placeholder="e.g. 350"
          className="w-full border border-gray-300 rounded-lg px-3 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-brand-500 focus:border-transparent"
        />
      </div>

      <button
        type="submit"
        disabled={loading}
        className="w-full bg-brand-600 hover:bg-brand-700 disabled:opacity-60 text-white font-medium py-2.5 rounded-lg text-sm transition-colors"
      >
        {loading ? "Analyzing…" : "Get Pricing Recommendation →"}
      </button>
    </form>
  );
}