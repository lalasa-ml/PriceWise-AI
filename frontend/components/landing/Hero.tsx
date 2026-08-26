"use client";

import Link from "next/link";
import { ArrowRight, BarChart3, Sparkles } from "lucide-react";

export default function Hero() {
  return (
    <section className="relative overflow-hidden bg-gradient-to-b from-blue-50 via-white to-white pt-36 pb-24">
      {/* Background Blur */}
      <div className="absolute -top-40 -right-32 h-96 w-96 rounded-full bg-blue-200 blur-3xl opacity-30" />
      <div className="absolute -bottom-32 -left-32 h-96 w-96 rounded-full bg-indigo-200 blur-3xl opacity-20" />

      <div className="relative mx-auto max-w-7xl px-6 lg:px-10">

        <div className="grid items-center gap-16 lg:grid-cols-2">

          {/* LEFT SIDE */}

          <div>

            {/* Badge */}

            <div className="mb-6 inline-flex items-center gap-2 rounded-full border border-blue-200 bg-blue-50 px-4 py-2 text-sm font-medium text-brand-700">
              <Sparkles size={16} />
              AI-Powered Pricing Intelligence
            </div>

            {/* Heading */}

            <h1 className="text-5xl font-extrabold leading-tight text-gray-900 lg:text-6xl">
              Price Products
              <span className="block text-brand-600">
                Smarter.
              </span>

              Sell More.
            </h1>

            {/* Description */}

            <p className="mt-8 max-w-xl text-lg leading-8 text-gray-600">
              Upload your product or enter product details and let
              PriceWise AI analyze competitor prices across multiple
              marketplaces to recommend the optimal selling price
              with AI-assisted market intelligence.
            </p>

            {/* Buttons */}

            <div className="mt-10 flex flex-wrap gap-4">

              <Link
                href="/signup"
                className="inline-flex items-center gap-2 rounded-xl bg-brand-600 px-7 py-4 font-semibold text-white shadow-lg transition hover:bg-brand-700"
              >
                Get Started Free
                <ArrowRight size={18} />
              </Link>

              <Link
                href="/login"
                className="rounded-xl border border-gray-300 bg-white px-7 py-4 font-semibold text-gray-700 transition hover:border-brand-600 hover:text-brand-600"
              >
                Login
              </Link>

            </div>

            {/* Stats */}

            <div className="mt-14 grid grid-cols-3 gap-8">

              <div>
                <h2 className="text-3xl font-bold text-brand-600">
                  AI
                </h2>

                <p className="mt-2 text-sm text-gray-500">
                  Assisted Pricing
                </p>
              </div>

              <div>
                <h2 className="text-3xl font-bold text-brand-600">
                  Multi
                </h2>

                <p className="mt-2 text-sm text-gray-500">
                  Marketplace Analysis
                </p>
              </div>

              <div>
                <h2 className="text-3xl font-bold text-brand-600">
                  Real-Time
                </h2>

                <p className="mt-2 text-sm text-gray-500">
                  Competitor Insights
                </p>
              </div>

            </div>

          </div>

          {/* RIGHT SIDE */}

          <div className="relative">

            {/* Shadow */}

            <div className="absolute inset-0 rounded-3xl bg-brand-600 blur-3xl opacity-10" />

            {/* Dashboard Card */}

            <div className="relative overflow-hidden rounded-3xl border border-gray-200 bg-white shadow-2xl">

              {/* Browser Header */}

              <div className="flex items-center gap-2 border-b border-gray-200 bg-gray-100 px-6 py-4">

                <div className="h-3 w-3 rounded-full bg-red-400" />

                <div className="h-3 w-3 rounded-full bg-yellow-400" />

                <div className="h-3 w-3 rounded-full bg-green-400" />

                <span className="ml-4 text-sm text-gray-500">
                  PriceWise Dashboard
                </span>

              </div>

              {/* Content */}

              <div className="space-y-6 p-8">

                {/* Card */}

                <div className="rounded-2xl bg-blue-50 p-6">

                  <div className="flex items-center justify-between">

                    <div>

                      <p className="text-sm text-gray-500">
                        AI Recommended Price
                      </p>

                      <h2 className="mt-2 text-4xl font-bold text-brand-600">
                        ₹4,559
                      </h2>

                    </div>

                    <BarChart3
                      size={48}
                      className="text-brand-600"
                    />

                  </div>

                </div>

                {/* Competitor Cards */}

                <div className="grid grid-cols-2 gap-4">

                  <div className="rounded-xl border border-gray-200 p-4">

                    <p className="text-sm text-gray-500">
                      Amazon
                    </p>

                    <h3 className="mt-1 text-xl font-semibold">
                      ₹4,167
                    </h3>

                  </div>

                  <div className="rounded-xl border border-gray-200 p-4">

                    <p className="text-sm text-gray-500">
                      Flipkart
                    </p>

                    <h3 className="mt-1 text-xl font-semibold">
                      ₹4,754
                    </h3>

                  </div>

                  <div className="rounded-xl border border-gray-200 p-4">

                    <p className="text-sm text-gray-500">
                      Croma
                    </p>

                    <h3 className="mt-1 text-xl font-semibold">
                      ₹3,845
                    </h3>

                  </div>

                  <div className="rounded-xl border border-gray-200 p-4">

                    <p className="text-sm text-gray-500">
                      Reliance Digital
                    </p>

                    <h3 className="mt-1 text-xl font-semibold">
                      ₹4,466
                    </h3>

                  </div>

                </div>

                {/* Bottom Banner */}

                <div className="rounded-xl bg-green-50 p-4">

                  <p className="font-medium text-green-700">
                    ✓ AI Recommendation Generated Successfully
                  </p>

                  <p className="mt-2 text-sm text-green-600">
                    Price optimized using competitor market analysis.
                  </p>

                </div>

              </div>

            </div>

          </div>

        </div>

      </div>
    </section>
  );
}