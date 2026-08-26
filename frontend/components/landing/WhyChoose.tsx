"use client";

import {
  Zap,
  BrainCircuit,
  ShieldCheck,
} from "lucide-react";

export default function WhyChoose() {
  return (
    <section className="bg-slate-50 py-24">
      <div className="max-w-7xl mx-auto px-6">

        <div className="grid lg:grid-cols-2 gap-16 items-center">

          {/* Left Side Image */}

          <div>
            <img
              src="/images/result.png"
              alt="PriceWise AI Recommendation"
              className="rounded-3xl shadow-2xl border border-slate-200"
            />
          </div>

          {/* Right Side */}

          <div>

            <span className="inline-flex bg-blue-100 text-blue-700 px-4 py-2 rounded-full text-sm font-semibold">
              Why PriceWise AI
            </span>

            <h2 className="mt-5 text-4xl font-bold text-gray-900 leading-tight">
              Pricing Intelligence Built for Modern Businesses
            </h2>

            <p className="mt-6 text-lg text-gray-600 leading-8">
              PriceWise AI helps sellers make smarter pricing decisions using
              real-time competitor analysis and intelligent recommendations,
              enabling better margins and faster decision-making.
            </p>

            <div className="mt-10 space-y-8">

              {/* Feature */}

              <div className="flex gap-5">

                <div className="h-14 w-14 rounded-2xl bg-blue-100 flex items-center justify-center">
                  <Zap className="text-blue-600" size={28} />
                </div>

                <div>
                  <h3 className="font-semibold text-xl">
                    Real-Time Competitor Analysis
                  </h3>

                  <p className="text-gray-600 mt-2">
                    Instantly gather competitor pricing from multiple online
                    marketplaces and compare products within seconds.
                  </p>
                </div>

              </div>

              {/* Feature */}

              <div className="flex gap-5">

                <div className="h-14 w-14 rounded-2xl bg-blue-100 flex items-center justify-center">
                  <BrainCircuit className="text-blue-600" size={28} />
                </div>

                <div>
                  <h3 className="font-semibold text-xl">
                    Intelligent Pricing Recommendations
                  </h3>

                  <p className="text-gray-600 mt-2">
                    Receive AI-assisted pricing suggestions based on competitor
                    data, pricing trends, and your product information.
                  </p>
                </div>

              </div>

              {/* Feature */}

              <div className="flex gap-5">

                <div className="h-14 w-14 rounded-2xl bg-blue-100 flex items-center justify-center">
                  <ShieldCheck className="text-blue-600" size={28} />
                </div>

                <div>
                  <h3 className="font-semibold text-xl">
                    Save & Revisit Analyses
                  </h3>

                  <p className="text-gray-600 mt-2">
                    Securely save previous pricing analyses and revisit them
                    anytime through your personalized dashboard.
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