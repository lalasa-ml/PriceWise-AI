"use client";

import { CheckCircle2, Clock3 } from "lucide-react";

export default function Roadmap() {
  return (
    <section
    id="roadmap"
    className="bg-white py-24"
    >
      <div className="max-w-7xl mx-auto px-6">

        <div className="text-center mb-16">

          <span className="inline-flex bg-blue-100 text-blue-700 px-4 py-2 rounded-full text-sm font-semibold">
            Product Roadmap
          </span>

          <h2 className="mt-5 text-4xl font-bold text-gray-900">
            Building the Future of Pricing Intelligence
          </h2>

          <p className="mt-5 text-lg text-gray-600 max-w-3xl mx-auto">
            We're continuously improving PriceWise AI to help businesses make
            faster, smarter, and more profitable pricing decisions.
          </p>

        </div>

        <div className="grid md:grid-cols-2 gap-10">

          {/* Phase 1 */}

          <div className="bg-white rounded-3xl border border-slate-200 shadow-lg p-10 hover:shadow-xl transition">

            <div className="flex items-center gap-3 mb-6">

              <span className="bg-blue-100 text-blue-700 px-4 py-2 rounded-full text-sm font-semibold">
                PHASE 1
              </span>

              <span className="text-green-600 font-semibold">
                Available Now
              </span>

            </div>

            <h3 className="text-2xl font-bold text-gray-900 mb-8">
              Core Intelligence
            </h3>

            <div className="space-y-6">

              <div className="flex items-start gap-4">
                <CheckCircle2
                  className="text-green-600 mt-1 flex-shrink-0"
                  size={22}
                />

                <div>
                  <h4 className="font-semibold">
                    AI-Assisted Price Recommendation
                  </h4>

                  <p className="text-gray-600 mt-1">
                    Generate intelligent pricing suggestions using competitor
                    market data and product details.
                  </p>
                </div>
              </div>

              <div className="flex items-start gap-4">
                <CheckCircle2
                  className="text-green-600 mt-1 flex-shrink-0"
                  size={22}
                />

                <div>
                  <h4 className="font-semibold">
                    Multi-Market Competitor Analysis
                  </h4>

                  <p className="text-gray-600 mt-1">
                    Collect competitor prices from multiple online marketplaces
                    to support pricing decisions.
                  </p>
                </div>
              </div>

              <div className="flex items-start gap-4">
                <CheckCircle2
                  className="text-green-600 mt-1 flex-shrink-0"
                  size={22}
                />

                <div>
                  <h4 className="font-semibold">
                    Pricing History & Dashboard
                  </h4>

                  <p className="text-gray-600 mt-1">
                    Save analyses securely and revisit previous pricing reports
                    anytime from your dashboard.
                  </p>
                </div>
              </div>

            </div>

          </div>

          {/* Phase 2 */}

          <div className="bg-slate-50 rounded-3xl border border-slate-200 shadow-lg p-10 hover:shadow-xl transition">

            <div className="flex items-center gap-3 mb-6">

              <span className="bg-slate-200 text-slate-700 px-4 py-2 rounded-full text-sm font-semibold">
                PHASE 2
              </span>

              <span className="text-blue-600 font-semibold">
                Coming Soon
              </span>

            </div>

            <h3 className="text-2xl font-bold text-gray-900 mb-8">
              Predictive Growth
            </h3>

            <div className="space-y-6">

              <div className="flex items-start gap-4">
                <Clock3
                  className="text-blue-600 mt-1 flex-shrink-0"
                  size={22}
                />

                <div>
                  <h4 className="font-semibold">
                    Demand Forecasting
                  </h4>

                  <p className="text-gray-600 mt-1">
                    Predict future demand trends and recommend optimal pricing
                    before market changes occur.
                  </p>
                </div>
              </div>

              <div className="flex items-start gap-4">
                <Clock3
                  className="text-blue-600 mt-1 flex-shrink-0"
                  size={22}
                />

                <div>
                  <h4 className="font-semibold">
                    Inventory Intelligence
                  </h4>

                  <p className="text-gray-600 mt-1">
                    Suggest pricing strategies based on stock availability,
                    product lifecycle, and sales velocity.
                  </p>
                </div>
              </div>

              <div className="flex items-start gap-4">
                <Clock3
                  className="text-blue-600 mt-1 flex-shrink-0"
                  size={22}
                />

                <div>
                  <h4 className="font-semibold">
                    Smart Price Alerts
                  </h4>

                  <p className="text-gray-600 mt-1">
                    Receive instant notifications whenever competitors change
                    their prices or market opportunities appear.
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