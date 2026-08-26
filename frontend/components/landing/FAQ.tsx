"use client";

import { useState } from "react";
import { ChevronDown } from "lucide-react";

const faqs = [
  {
    question: "How does PriceWise AI generate pricing recommendations?",
    answer:
      "PriceWise AI analyzes your product information together with real-time competitor prices collected from multiple online marketplaces. It then recommends an optimal selling price using AI-assisted pricing logic.",
  },
  {
    question: "Which marketplaces are supported?",
    answer:
      "The current MVP analyzes products from popular online marketplaces using live market data. More marketplace integrations will be added in future releases.",
  },
  {
    question: "Do I need technical knowledge to use PriceWise AI?",
    answer:
      "No. Simply upload a product image (optional), enter product details, and PriceWise AI automatically performs the market analysis and recommends a selling price.",
  },
  {
    question: "Can I save my pricing analyses?",
    answer:
      "Yes. Every completed pricing analysis can be saved to your account so you can revisit it later from your dashboard.",
  },
  {
    question: "Is PriceWise AI suitable for small businesses?",
    answer:
      "Absolutely. The MVP is designed for startups, small businesses, and individual sellers who want smarter pricing decisions without expensive enterprise software.",
  },
];

export default function FAQ() {
  const [open, setOpen] =useState<number | null>(0);

  return (
    <section id="faq" className="bg-white py-24">
      <div className="mx-auto max-w-4xl px-6">
        <div className="text-center mb-14">
          <span className="rounded-full bg-blue-100 px-4 py-2 text-sm font-semibold text-blue-700">
            FAQ
          </span>

          <h2 className="mt-4 text-4xl font-bold text-gray-900">
            Frequently Asked Questions
          </h2>

          <p className="mt-4 text-lg text-gray-600">
            Everything you need to know about PriceWise AI.
          </p>
        </div>

        <div className="space-y-4">
          {faqs.map((faq, index) => (
            <div
              key={index}
              className="overflow-hidden rounded-2xl border border-gray-200 bg-white shadow-sm transition hover:shadow-md"
            >
              <button
                onClick={() =>
                  setOpen(open === index ? null : index)
                }
                className="flex w-full items-center justify-between px-6 py-5 text-left"
              >
                <span className="text-lg font-semibold text-gray-900">
                  {faq.question}
                </span>

                <ChevronDown
                  className={`h-5 w-5 text-gray-500 transition-transform duration-300 ${
                    open === index ? "rotate-180" : ""
                  }`}
                />
              </button>

              <div
                className={`grid transition-all duration-300 ${
                  open === index
                    ? "grid-rows-[1fr]"
                    : "grid-rows-[0fr]"
                }`}
              >
                <div className="overflow-hidden">
                  <p className="px-6 pb-6 text-gray-600 leading-7">
                    {faq.answer}
                  </p>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}