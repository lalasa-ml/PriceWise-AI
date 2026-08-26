"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";

import Navbar from "@/components/Navbar";
import LoadingSpinner from "@/components/LoadingSpinner";
import { supabase } from "@/lib/supabase";

import {
  getRecentAnalyses,
  getDashboardSavedAnalyses,
  getAllSavedAnalyses,
  getMyProfile,
  type Analysis,
  type Profile,
} from "@/lib/api";


const POSITION_STYLES: Record<string, string> = {
  budget: "bg-green-100 text-green-700",
  mid_market: "bg-blue-100 text-blue-700",
  premium: "bg-purple-100 text-purple-700",
};

export default function DashboardPage() {
  const router = useRouter();

  const [recentAnalyses, setRecentAnalyses] = useState<Analysis[]>([]);
  const [savedAnalyses, setSavedAnalyses] = useState<Analysis[]>([]);
  const [savedCount, setSavedCount] = useState(0);
  const [profile, setProfile] = useState<Profile | null>(null);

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
        const [recent, saved, allSaved, profileInfo] = await Promise.all([
        getRecentAnalyses(),
        getDashboardSavedAnalyses(),
        getAllSavedAnalyses(),
        getMyProfile(),
      ]);

        setRecentAnalyses(recent);
        setSavedAnalyses(saved);
        setSavedCount(allSaved.length);
        setProfile(profileInfo);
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
      <div className="min-h-screen flex items-center justify-center">
        <LoadingSpinner size="lg" />
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />

      <main className="max-w-5xl mx-auto px-4 py-8">

        {/* Welcome */}

        <div className="mb-8">
          <h1 className="text-3xl font-bold">
            Welcome back
            {profile?.first_name ? `, ${profile.first_name}` : ""} 👋
          </h1>

          <p className="text-gray-500 mt-2">
            Here's your pricing dashboard.
          </p>
        </div>

        {/* Stats */}

        <div className="grid grid-cols-1 md:grid-cols-3 gap-5 mb-8">

          <div className="bg-white rounded-xl border p-5">
            <p className="text-sm text-gray-500">
              Saved Analyses
            </p>

            <p className="text-3xl font-bold">
              {savedCount}
            </p>
          </div>

          <div className="bg-white rounded-xl border p-5">
            <p className="text-sm text-gray-500">
              Credits Used
            </p>

            <p className="text-3xl font-bold">
              {profile?.credits_used ?? 0}

              <span className="text-sm text-gray-400 font-normal">
                {" "}
                / {profile?.credits_limit ?? 100}
              </span>
            </p>
          </div>

          <div className="bg-white rounded-xl border p-5">
            <p className="text-sm text-gray-500">
              Current Plan
            </p>

            <p className="text-3xl font-bold capitalize">
              {profile?.plan ?? "Free"}
            </p>
          </div>

        </div>

        {/* Recent */}

        <div className="bg-white rounded-2xl border p-6 mb-8">

          <div className="flex justify-between items-center mb-5">

            <h2 className="text-xl font-semibold">
              Recent Analyses
            </h2>

            <div className="flex gap-3">

              <Link
                href="/history"
                className="text-brand-600 font-medium hover:underline"
              >
                View All →
              </Link>

              <Link
                href="/analyze"
                className="bg-brand-600 text-white px-4 py-2 rounded-lg hover:bg-brand-700"
              >
                + New Analysis
              </Link>

            </div>

          </div>

          {recentAnalyses.length === 0 ? (

            <p className="text-gray-500">
              No analyses yet.
            </p>

          ) : (

            <div className="divide-y">

              {recentAnalyses.map((analysis) => (

                <div
                  key={analysis.id}
                  onClick={() => router.push(`/analyze?id=${analysis.id}`)}
                  className="py-4 flex justify-between items-center cursor-pointer hover:bg-gray-50 px-2 rounded-lg"
                >

                  <div>

                    <p className="font-semibold">
                      {analysis.product_name}
                    </p>

                    <p className="text-xs text-gray-500">

                      {new Date(
                        analysis.created_at
                      ).toLocaleDateString("en-IN")}

                    </p>

                  </div>

                  <div className="flex items-center gap-3">

                    <span
                      className={`text-xs px-3 py-1 rounded-full ${
                        POSITION_STYLES[
                          analysis.market_position
                        ] || "bg-gray-100"
                      }`}
                    >
                      {analysis.market_position.replace("_", " ")}
                    </span>

                    <span className="font-bold">
                      {analysis.recommended_price != null
                      ? `₹${analysis.recommended_price.toFixed(2)}`
                      : "N/A"}
                    </span>

                  </div>

                </div>

              ))}

            </div>

          )}

        </div>

        {/* Saved */}

        {/* Saved */}

<div className="bg-white rounded-2xl border p-6">

  <div className="flex justify-between items-center mb-5">

    <h2 className="text-xl font-semibold">
      Saved Analyses
    </h2>

    <Link
      href="/saved"
      className="text-brand-600 font-medium hover:underline"
    >
      View All →
    </Link>

  </div>

  {savedAnalyses.length === 0 ? (

    <p className="text-gray-500">
      You haven't saved any analyses.
    </p>

  ) : (

    <div className="divide-y">

      {savedAnalyses.map((analysis) => (

        <div
          key={analysis.id}
          onClick={() => router.push(`/analyze?id=${analysis.id}`)}
          className="py-4 flex justify-between items-center cursor-pointer hover:bg-gray-50 px-2 rounded-lg"
        >

          <div>

            <p className="font-semibold">
              {analysis.product_name}
            </p>

            <p className="text-xs text-gray-500">
              {new Date(
                analysis.created_at
              ).toLocaleDateString("en-IN")}
            </p>

          </div>

          <div className="flex items-center gap-3">

            <span
              className={`text-xs px-3 py-1 rounded-full ${
                POSITION_STYLES[
                  analysis.market_position
                ] || "bg-gray-100"
              }`}
            >
              {analysis.market_position.replace("_", " ")}
            </span>

            <span className="font-bold">
              {analysis.recommended_price != null
                ? `₹${analysis.recommended_price.toFixed(2)}`
                : "N/A"}
            </span>

          </div>

        </div>

      ))}

    </div>

  )}

</div>

        {/* Auto Delete */}

        <div className="mt-6 bg-yellow-50 border border-yellow-200 rounded-xl p-4">

          <p className="text-sm text-yellow-800">

            ℹ️ Analysis history is automatically deleted after
            <strong> 60 days </strong>
            to keep your dashboard clean. Saved analyses remain easy to access during this period.

          </p>

        </div>

      </main>
    </div>
  );
}