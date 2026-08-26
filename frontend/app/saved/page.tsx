"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";

import Navbar from "@/components/Navbar";
import LoadingSpinner from "@/components/LoadingSpinner";
import { supabase } from "@/lib/supabase";

import {
  getAllSavedAnalyses,
  type Analysis,
} from "@/lib/api";

const POSITION_STYLES: Record<string, string> = {
  budget: "bg-green-100 text-green-700",
  mid_market: "bg-blue-100 text-blue-700",
  premium: "bg-purple-100 text-purple-700",
};

export default function SavedPage() {
  const router = useRouter();

  const [savedAnalyses, setSavedAnalyses] = useState<Analysis[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function load() {
      const {
        data: { session },
      } = await supabase.auth.getSession();

      if (!session) {
        router.push("/login");
        return;
      }

      try {
        const data = await getAllSavedAnalyses();
        setSavedAnalyses(data);
      } catch (error) {
        console.error(error);
      } finally {
        setLoading(false);
      }
    }

    load();
  }, [router]);

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <LoadingSpinner size="lg" />
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />

      <main className="max-w-5xl mx-auto px-4 py-8">

        <div className="mb-8">
          <h1 className="text-3xl font-bold">
            Saved Analyses
          </h1>

          <p className="text-gray-500 mt-2">
            View all your saved pricing recommendations.
          </p>
        </div>

        <div className="bg-white rounded-2xl border p-6">

          {savedAnalyses.length === 0 ? (

            <div className="text-center py-12">

              <p className="text-lg font-medium text-gray-700">
                No saved analyses found.
              </p>

              <p className="text-gray-500 mt-2">
                Save an analysis from the results page to access it later.
              </p>

            </div>

          ) : (

            <div className="divide-y">

              {savedAnalyses.map((analysis) => (

                <div
                  key={analysis.id}
                  onClick={() =>
                    router.push(`/analyze?id=${analysis.id}`)
                  }
                  className="py-5 px-2 flex justify-between items-center cursor-pointer hover:bg-gray-50 rounded-lg transition"
                >

                  <div>

                    <p className="font-semibold text-lg">
                      {analysis.product_name}
                    </p>

                    <p className="text-sm text-gray-500 mt-1">
                      {analysis.category.replace("_", " ")}
                    </p>

                    <p className="text-xs text-gray-400 mt-1">
                      Saved on{" "}
                      {new Date(
                        analysis.created_at
                      ).toLocaleDateString("en-IN")}
                    </p>

                  </div>

                  <div className="text-right">

                    <span
                      className={`inline-block px-3 py-1 rounded-full text-xs mb-2 ${
                        POSITION_STYLES[
                          analysis.market_position
                        ] || "bg-gray-100"
                      }`}
                    >
                      {analysis.market_position.replace("_", " ")}
                    </span>

                    <p className="text-xl font-bold">
                      ₹
                      {analysis.recommended_price.toFixed(2)}
                    </p>

                  </div>

                </div>

              ))}

            </div>

          )}

        </div>

      </main>
    </div>
  );
}