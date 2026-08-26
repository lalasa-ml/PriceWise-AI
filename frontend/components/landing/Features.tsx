import {
  BrainCircuit,
  ImagePlus,
  Store,
  TrendingUp,
  History,
  Bookmark,
} from "lucide-react";

const features = [
  {
    icon: BrainCircuit,
    title: "AI-Assisted Price Recommendation",
    description:
      "Generate intelligent pricing recommendations using competitor market analysis and AI-assisted pricing insights.",
  },
  {
    icon: Store,
    title: "Multi-Market Competitor Analysis",
    description:
      "Compare competitor prices from multiple online marketplaces to understand the current market landscape.",
  },
  {
    icon: ImagePlus,
    title: "Image & Product Upload",
    description:
      "Upload a product image or manually enter product details for a complete pricing analysis workflow.",
  },
  {
    icon: TrendingUp,
    title: "Market Price Intelligence",
    description:
      "View recommended price ranges, market positioning, confidence level, and competitor price comparisons.",
  },
  {
    icon: History,
    title: "Analysis History",
    description:
      "Access your previous pricing analyses anytime without repeating the entire pricing process.",
  },
  {
    icon: Bookmark,
    title: "Save Pricing Reports",
    description:
      "Save important pricing recommendations and revisit them later from your personal dashboard.",
  },
];

export default function Features() {
  return (
    <section
      id="features"
      className="bg-gray-50 py-24"
    >
      <div className="mx-auto max-w-7xl px-6 lg:px-10">

        {/* Section Heading */}

        <div className="mx-auto max-w-3xl text-center">

          <span className="rounded-full bg-blue-100 px-4 py-2 text-sm font-semibold text-brand-600">
            Core Features
          </span>

          <h2 className="mt-6 text-4xl font-bold text-gray-900">
            Everything You Need for Smarter Pricing
          </h2>

          <p className="mt-6 text-lg leading-8 text-gray-600">
            PriceWise AI combines competitor market analysis,
            AI-assisted recommendations, and an intuitive workflow
            to help businesses make confident pricing decisions.
          </p>

        </div>

        {/* Cards */}

        <div className="mt-16 grid gap-8 md:grid-cols-2 lg:grid-cols-3">

          {features.map((feature) => {

            const Icon = feature.icon;

            return (
              <div
                key={feature.title}
                className="group rounded-2xl border border-gray-200 bg-white p-8 shadow-sm transition-all duration-300 hover:-translate-y-2 hover:border-brand-600 hover:shadow-xl"
              >
                <div className="mb-6 flex h-14 w-14 items-center justify-center rounded-xl bg-blue-50 transition-colors group-hover:bg-brand-600">

                  <Icon
                    className="text-brand-600 group-hover:text-white"
                    size={28}
                  />

                </div>

                <h3 className="text-xl font-semibold text-gray-900">
                  {feature.title}
                </h3>

                <p className="mt-4 leading-7 text-gray-600">
                  {feature.description}
                </p>

              </div>
            );
          })}

        </div>
      </div>
    </section>
  );
}