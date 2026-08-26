"use client";

import Link from "next/link";
import { ArrowRight, Sparkles } from "lucide-react";

export default function CTA() {
  return (
    <section className="py-24 bg-gradient-to-br from-blue-600 via-blue-700 to-indigo-800 text-white">
      <div className="max-w-6xl mx-auto px-6">
        <div className="rounded-3xl border border-white/10 bg-white/10 backdrop-blur-xl p-10 md:p-16 text-center shadow-2xl">

          <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-white/15 border border-white/20 mb-6">
            <Sparkles className="w-4 h-4" />
            <span className="text-sm font-medium">
              Start using PriceWise AI today
            </span>
          </div>

          <h2 className="text-4xl md:text-5xl font-bold mb-6 leading-tight">
            Ready to Price Smarter?
          </h2>

          <p className="text-lg md:text-xl text-blue-100 max-w-3xl mx-auto mb-10">
            Upload your product, analyze competitor pricing across multiple
            marketplaces, and receive intelligent pricing recommendations within
            seconds.
          </p>

          <div className="flex flex-col sm:flex-row justify-center gap-5">

            <Link
              href="/signup"
              className="inline-flex items-center justify-center gap-2 bg-white text-blue-700 px-8 py-4 rounded-xl font-semibold shadow-lg hover:shadow-2xl hover:scale-105 transition"
            >
              Get Started Free
              <ArrowRight size={20} />
            </Link>

            <Link
              href="/login"
              className="inline-flex items-center justify-center px-8 py-4 rounded-xl border border-white/30 hover:bg-white/10 transition font-semibold"
            >
              Sign In
            </Link>

          </div>

          <div className="mt-10 flex flex-wrap justify-center gap-8 text-sm text-blue-100">

            <div className="flex items-center gap-2">
              ✅ Free to Start
            </div>

            <div className="flex items-center gap-2">
              🔒 Secure Authentication
            </div>

            <div className="flex items-center gap-2">
              ⚡ AI-Powered Pricing
            </div>

          </div>

        </div>
      </div>
    </section>
  );
}