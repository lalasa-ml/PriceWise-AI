"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";

import Navbar from "@/components/Navbar";
import LoadingSpinner from "@/components/LoadingSpinner";
import { supabase } from "@/lib/supabase";
import { getAllAnalyses, type Analysis } from "@/lib/api";


const POSITION_STYLES: Record<string, string> = {
  budget: "bg-green-100 text-green-700",
  mid_market: "bg-blue-100 text-blue-700",
  premium: "bg-purple-100 text-purple-700",
};

export default function HistoryPage() {
  const router = useRouter();

  const [analyses, setAnalyses] = useState<Analysis[]>([]);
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
        const data: Analysis[] = await getAllAnalyses();
        setAnalyses(data);
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    }

    load();
  }, [router]);

  if (loading) {
    return (
      <div className="min-h-screen flex justify-center items-center">
        <LoadingSpinner size="lg" />
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">

      <Navbar />

      <main className="max-w-6xl mx-auto px-4 py-8">

        <div className="flex justify-between items-center mb-8">

          <div>

            <h1 className="text-3xl font-bold">
              Analysis History
            </h1>

            <p className="text-gray-500 mt-2">
              View every pricing recommendation you've generated.
            </p>

          </div>

          <div className="flex gap-3">

            <Link
              href="/dashboard"
              className="border border-gray-300 px-4 py-2 rounded-lg hover:bg-gray-100"
            >
              ← Dashboard
            </Link>

            <Link
              href="/analyze"
              className="bg-brand-600 text-white px-4 py-2 rounded-lg hover:bg-brand-700"
            >
              + New Analysis
            </Link>

          </div>

        </div>

        {analyses.length === 0 ? (

          <div className="bg-white rounded-xl border p-10 text-center">

            <div className="text-5xl mb-3">
              📊
            </div>

            <h2 className="font-semibold text-lg">
              No Analysis History
            </h2>

            <p className="text-gray-500 mt-2">
              Start by analysing your first product.
            </p>

            <Link
              href="/analyze"
              className="inline-block mt-6 bg-brand-600 text-white px-5 py-2 rounded-lg hover:bg-brand-700"
            >
              New Analysis
            </Link>

          </div>

        ) : (

          <div className="bg-white rounded-2xl border shadow-sm overflow-hidden">

            <div className="grid grid-cols-12 bg-gray-100 px-6 py-3 font-semibold text-gray-700 text-sm">

              <div className="col-span-4">
                Product
              </div>

              <div className="col-span-2">
                Position
              </div>

              <div className="col-span-2">
                Price
              </div>

              <div className="col-span-2">
                Saved
              </div>

              <div className="col-span-2">
                Date
              </div>

            </div>

            {analyses.map((analysis) => (

              <div
                key={analysis.id}
                onClick={() => router.push(`/analyze?id=${analysis.id}`)}
                className="grid grid-cols-12 px-6 py-5 border-t hover:bg-gray-50 cursor-pointer transition-colors"
              >

                <div className="col-span-4">

                  <p className="font-semibold">
                    {analysis.product_name}
                  </p>

                  <p className="text-sm text-gray-500">
                    {analysis.category}
                  </p>

                </div>

                <div className="col-span-2">

                  <span
                    className={`text-xs px-3 py-1 rounded-full ${
                      POSITION_STYLES[
                        analysis.market_position
                      ] || "bg-gray-100 text-gray-700"
                    }`}
                  >
                    {analysis.market_position.replace("_", " ")}
                  </span>

                </div>

                <div className="col-span-2 font-semibold">

                  ₹{analysis.recommended_price.toFixed(2)}

                </div>

                <div className="col-span-2">

                  {analysis.is_saved ? (

                    <span className="text-green-600 font-medium">
                      ✓ Saved
                    </span>

                  ) : (

                    <span className="text-gray-400">
                      —
                    </span>

                  )}

                </div>

                <div className="col-span-2 text-sm text-gray-500">

                  {new Date(
                    analysis.created_at
                  ).toLocaleDateString("en-IN", {
                    day: "numeric",
                    month: "short",
                    year: "numeric",
                  })}

                </div>

              </div>

            ))}

          </div>

        )}

        <div className="mt-6 bg-yellow-50 border border-yellow-200 rounded-xl p-4">

          <p className="text-sm text-yellow-800">

            ℹ️ Pricing history is automatically deleted after
            <strong> 60 days </strong>
            to keep your dashboard organized. If you need a recommendation later, you can easily run a new analysis.

          </p>

        </div>

      </main>

    </div>
  );
}