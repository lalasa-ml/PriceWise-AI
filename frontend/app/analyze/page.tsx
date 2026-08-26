"use client";

import { useState, useEffect } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import Navbar from "@/components/Navbar";
import ImageUploader from "@/components/ImageUploader";
import ProductForm from "@/components/ProductForm";
import ResultCard from "@/components/ResultCard";
import LoadingSpinner from "@/components/LoadingSpinner";
import { supabase } from "@/lib/supabase";
import {
  createAnalysis,
  toggleSaveAnalysis,
  getAnalysis,
} from "@/lib/api";

type Tab = "image" | "manual";

interface AnalysisResult {
  id: string;
  product_name: string;
  category: string;
  image_url?: string;
  is_saved?: boolean;
  recommended_price: number;
  price_floor: number;
  price_ceiling: number;
  market_position: string;
  confidence: string;
  rationale: string;
  competitor_prices: any[];
  implied_margin_pct?: number;
  cost_price?: number;
}

export default function AnalyzePage() {
  const router = useRouter();
  const searchParams = useSearchParams();

  const analysisId = searchParams.get("id");

  const [tab, setTab] = useState<Tab>("image");
  const [imageFile, setImageFile] = useState<File | null>(null);
  const [imagePreviewUrl, setImagePreviewUrl] = useState<string | null>(null);

  const [loading, setLoading] = useState(false);

  const [result, setResult] = useState<AnalysisResult | null>(null);

  const [isSaved, setIsSaved] = useState(false);

  const [error, setError] = useState("");

  // -----------------------------
  // Authentication
  // -----------------------------
  useEffect(() => {
    async function checkSession() {
      const {
        data: { session },
      } = await supabase.auth.getSession();

      if (!session) {
        router.push("/login");
      }
    }

    checkSession();
  }, [router]);

  // -----------------------------
  // Load saved analysis
  // -----------------------------
  useEffect(() => {
    async function loadAnalysis() {
      if (!analysisId) return;

      try {
        setLoading(true);

        const data = (await getAnalysis(
          analysisId
        )) as AnalysisResult;

        setResult(data);

        setIsSaved(data.is_saved ?? false);
      } catch (err) {
        console.error(err);
        setError("Unable to load analysis.");
      } finally {
        setLoading(false);
      }
    }

    loadAnalysis();
  }, [analysisId]);

  // -----------------------------
  // Create new analysis
  // -----------------------------
  async function handleFormSubmit(formData: {
    product_name: string;
    category: string;
    description: string;
    cost_price: string;
  }) {
    setLoading(true);
    setError("");
    setResult(null);

    try {
      let imageBase64: string | undefined = undefined;

      if (imageFile) {
        imageBase64 = await new Promise<string>((resolve) => {
            const reader = new FileReader();

            reader.onloadend = () => {
              resolve(reader.result as string);
            };

            reader.readAsDataURL(imageFile);
         });
        }
      const payload = {
        product_name: formData.product_name,
        category: formData.category,
        description: formData.description || undefined,
        cost_price: formData.cost_price
          ? parseFloat(formData.cost_price)
          : undefined,
        image_url: imageBase64,
      };

      const data = (await createAnalysis(
        payload
      )) as AnalysisResult;

      setResult(data);
    } catch (err: any) {
      setError(
        err.message ||
          "Failed to run analysis."
      );
    } finally {
      setLoading(false);
    }
  }

  // -----------------------------
  // Save analysis
  // -----------------------------
  async function handleSave() {
  if (!result) return;

  try {
    const response = await toggleSaveAnalysis(result.id);

    setIsSaved(response.is_saved);

    setResult({
      ...result,
      is_saved: response.is_saved,
    });
  } catch (err) {
    console.error(err);
  }
}

  // -----------------------------
  // New analysis
  // -----------------------------
  function handleNewAnalysis() {
    setResult(null);

    setImageFile(null);

    setImagePreviewUrl(null);

    setIsSaved(false);

    setError("");

    router.push("/analyze");
  }

  // -----------------------------
  // Loading Screen
  // -----------------------------
  if (loading && !result) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <LoadingSpinner size="lg" />
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />

      <main className="max-w-2xl mx-auto px-4 sm:px-6 py-8">

        <div className="mb-6">
          <h1 className="text-2xl font-bold text-gray-900">
            New Pricing Analysis
          </h1>

          <p className="text-gray-500 text-sm mt-1">
            Upload a photo or enter your product details to get
            an AI-powered pricing recommendation.
          </p>
        </div>

        {!result ? (
          <div className="bg-white rounded-2xl border border-gray-200 p-6 shadow-sm">

            {/* Tabs */}

            <div className="flex bg-gray-100 rounded-lg p-1 mb-6">

              <button
                onClick={() => setTab("image")}
                className={`flex-1 text-sm font-medium py-2 rounded-md transition-colors ${
                  tab === "image"
                    ? "bg-white text-gray-900 shadow-sm"
                    : "text-gray-500 hover:text-gray-700"
                }`}
              >
                📷 Upload Image
              </button>

              <button
                onClick={() => setTab("manual")}
                className={`flex-1 text-sm font-medium py-2 rounded-md transition-colors ${
                  tab === "manual"
                    ? "bg-white text-gray-900 shadow-sm"
                    : "text-gray-500 hover:text-gray-700"
                }`}
              >
                ✏️ Enter Manually
              </button>

            </div>

            {/* Upload */}

            {tab === "image" && (
              <div className="space-y-5">

                <ImageUploader
                  onImageSelected={(url, file) => {
                    setImagePreviewUrl(url);
                    setImageFile(file);
                    setTab("manual");
                  }}
                />

                {imageFile && (
                  <p className="text-sm text-brand-600 text-center">
                    ✓ Image selected — fill in product details
                    below
                  </p>
                )}

              </div>
            )}

            {/* Manual */}

            {tab === "manual" && (
              <>

                {error && (
                  <div className="mb-4 bg-red-50 border border-red-200 text-red-700 text-sm rounded-lg px-4 py-3">
                    {error}
                  </div>
                )}

                {loading ? (
                  <div className="flex flex-col items-center py-12 gap-4">

                    <LoadingSpinner size="lg" />

                    <div className="text-center">

                      <p className="font-medium text-gray-700">
                        Analyzing your product…
                      </p>

                      <p className="text-sm text-gray-400 mt-1">
                        Gathering competitor prices and generating
                        your recommendation
                      </p>

                    </div>

                  </div>
                ) : (
                  <ProductForm
                    onSubmit={handleFormSubmit}
                    loading={loading}
                  />
                )}

              </>
            )}

          </div>
        ) : (
          <ResultCard
            analysis={result}
            onSave={handleSave}
            onNewAnalysis={handleNewAnalysis}
            isSaved={isSaved}
          />
        )}

      </main>
    </div>
  );
}