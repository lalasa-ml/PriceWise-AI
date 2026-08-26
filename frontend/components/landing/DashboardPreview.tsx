"use client";

import Image from "next/image";
import {
  ArrowRight,
  CheckCircle,
} from "lucide-react";

export default function DashboardPreview() {
  return (
    <section
      id="preview"
      className="bg-gray-50 py-24"
    >
      <div className="mx-auto max-w-7xl px-6 lg:px-10">

        {/* Heading */}

        <div className="mx-auto max-w-3xl text-center">

          <span className="rounded-full bg-blue-100 px-4 py-2 text-sm font-semibold text-brand-600">
            Product Preview
          </span>

          <h2 className="mt-6 text-4xl font-bold text-gray-900">
            A Complete AI Pricing Workspace
          </h2>

          <p className="mt-6 text-lg leading-8 text-gray-600">
            Every pricing decision happens from one beautiful,
            easy-to-use dashboard designed for speed and simplicity.
          </p>

        </div>

        {/* Dashboard Image */}

        <div className="mt-16">

          <div className="overflow-hidden rounded-3xl border border-gray-200 bg-white shadow-2xl">

            <Image
              src="/images/dashboard.png"
              alt="PriceWise Dashboard"
              width={1600}
              height={900}
              className="w-full"
              priority
            />

          </div>

        </div>

        {/* Bottom Section */}

        <div className="mt-20 grid gap-14 lg:grid-cols-2 lg:items-center">

          {/* Left */}

          <div>

            <h3 className="text-3xl font-bold text-gray-900">
              Everything You Need to Price Smarter
            </h3>

            <p className="mt-6 text-lg leading-8 text-gray-600">
              Upload your product, compare live competitor prices,
              receive AI-assisted recommendations, and save analyses
              for future reference—all from a single intuitive
              interface.
            </p>

            <div className="mt-10 space-y-6">

              <div className="flex items-start gap-4">

                <CheckCircle
                  className="mt-1 text-brand-600"
                  size={22}
                />

                <div>

                  <h4 className="font-semibold text-gray-900">
                    Clean Dashboard
                  </h4>

                  <p className="text-gray-600">
                    View all pricing analyses, saved reports, and
                    account information in one place.
                  </p>

                </div>

              </div>

              <div className="flex items-start gap-4">

                <CheckCircle
                  className="mt-1 text-brand-600"
                  size={22}
                />

                <div>

                  <h4 className="font-semibold text-gray-900">
                    AI Market Analysis
                  </h4>

                  <p className="text-gray-600">
                    Analyze competitor pricing across multiple
                    marketplaces before making pricing decisions.
                  </p>

                </div>

              </div>

              <div className="flex items-start gap-4">

                <CheckCircle
                  className="mt-1 text-brand-600"
                  size={22}
                />

                <div>

                  <h4 className="font-semibold text-gray-900">
                    Save Every Analysis
                  </h4>

                  <p className="text-gray-600">
                    Never lose previous recommendations. Revisit your
                    pricing history whenever you need.
                  </p>

                </div>

              </div>

            </div>

          </div>

          {/* Right */}

          <div className="space-y-8">

            {/* Analysis Form */}

            <div className="overflow-hidden rounded-2xl border bg-white shadow-lg">

              <Image
                src="/images/analyze.png"
                alt="Analyze Product"
                width={900}
                height={600}
                className="w-full"
              />

            </div>

            {/* Result */}

            <div className="overflow-hidden rounded-2xl border bg-white shadow-lg">

              <Image
                src="/images/result.png"
                alt="AI Recommendation"
                width={900}
                height={600}
                className="w-full"
              />

            </div>

          </div>

        </div>

        {/* Bottom CTA */}

        <div className="mt-20 text-center">

          <a
            href="/signup"
            className="inline-flex items-center gap-3 rounded-full bg-brand-600 px-8 py-4 font-semibold text-white transition hover:bg-blue-700"
          >
            Try PriceWise AI
            <ArrowRight size={20} />
          </a>

        </div>

      </div>
    </section>
  );
}