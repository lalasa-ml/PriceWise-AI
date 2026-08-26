import {
  UploadCloud,
  ClipboardList,
  BrainCircuit,
  BadgeIndianRupee,
} from "lucide-react";

const steps = [
  {
    icon: UploadCloud,
    title: "Upload Product",
    description:
      "Upload a product image or start by entering your product details to begin a new pricing analysis.",
  },
  {
    icon: ClipboardList,
    title: "Enter Product Details",
    description:
      "Provide product name, category, description, and optional cost price to improve recommendation quality.",
  },
  {
    icon: BrainCircuit,
    title: "AI Market Analysis",
    description:
      "PriceWise AI analyzes competitor prices across multiple marketplaces and evaluates the current market position.",
  },
  {
    icon: BadgeIndianRupee,
    title: "Get Smart Recommendation",
    description:
      "Receive an AI-assisted recommended price, competitor comparison, pricing range, confidence score, and save the analysis for future reference.",
  },
];

export default function HowItWorks() {
  return (
    <section
      id="how-it-works"
      className="bg-white py-24"
    >
      <div className="mx-auto max-w-7xl px-6 lg:px-10">

        {/* Heading */}

        <div className="mx-auto max-w-3xl text-center">

          <span className="rounded-full bg-blue-100 px-4 py-2 text-sm font-semibold text-brand-600">
            How It Works
          </span>

          <h2 className="mt-6 text-4xl font-bold text-gray-900">
            Get an AI Pricing Recommendation in Four Simple Steps
          </h2>

          <p className="mt-6 text-lg leading-8 text-gray-600">
            PriceWise AI makes pricing decisions simple by combining
            product information with real-time competitor market
            intelligence.
          </p>

        </div>

        {/* Timeline */}

        <div className="relative mt-20">

          {/* Desktop Connecting Line */}

          <div className="absolute left-0 right-0 top-10 hidden h-1 bg-blue-100 lg:block"></div>

          <div className="grid gap-10 lg:grid-cols-4">

            {steps.map((step, index) => {
              const Icon = step.icon;

              return (
                <div
                  key={step.title}
                  className="relative text-center"
                >

                  {/* Number */}

                  <div className="relative mx-auto flex h-20 w-20 items-center justify-center rounded-full bg-brand-600 shadow-lg">

                    <Icon
                      className="text-white"
                      size={34}
                    />

                    <div className="absolute -right-2 -top-2 flex h-8 w-8 items-center justify-center rounded-full bg-white text-sm font-bold text-brand-600 shadow-md">
                      {index + 1}
                    </div>

                  </div>

                  {/* Title */}

                  <h3 className="mt-8 text-xl font-semibold text-gray-900">
                    {step.title}
                  </h3>

                  {/* Description */}

                  <p className="mt-4 leading-7 text-gray-600">
                    {step.description}
                  </p>

                </div>
              );
            })}

          </div>
        </div>

        {/* Bottom Highlight */}

        <div className="mt-20 rounded-3xl bg-gradient-to-r from-brand-600 to-blue-700 p-10 text-center text-white shadow-xl">

          <h3 className="text-3xl font-bold">
            From Product Upload to Pricing Decision
          </h3>

          <p className="mx-auto mt-4 max-w-3xl text-lg leading-8 text-blue-100">
            The complete pricing workflow takes only a few moments.
            Simply upload your product, provide its details, and let
            PriceWise AI analyze competitor pricing to generate an
            intelligent recommendation tailored to the current market.
          </p>

        </div>

      </div>
    </section>
  );
}