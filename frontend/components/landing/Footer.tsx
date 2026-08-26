import Link from "next/link";

export default function Footer() {
  return (
    <footer className="border-t border-slate-200 bg-white">
      <div className="mx-auto max-w-7xl px-6 py-12">
        <div className="grid gap-10 md:grid-cols-4">
          {/* Brand */}
          <div className="md:col-span-2">
            <h2 className="text-2xl font-bold text-blue-600">
              PriceWise AI
            </h2>

            <p className="mt-4 max-w-md text-slate-600 leading-7">
              AI-powered pricing intelligence that helps businesses analyze
              competitor prices, optimize selling prices, and maximize profits
              through data-driven recommendations.
            </p>

            <div className="mt-6 flex gap-3">
              <span className="rounded-full bg-blue-100 px-3 py-1 text-sm font-medium text-blue-700">
                AI Pricing
              </span>

              <span className="rounded-full bg-green-100 px-3 py-1 text-sm font-medium text-green-700">
                Market Analysis
              </span>

              <span className="rounded-full bg-purple-100 px-3 py-1 text-sm font-medium text-purple-700">
                MVP
              </span>
            </div>
          </div>

          {/* Product */}
          <div>
            <h3 className="font-semibold text-slate-900">
              Product
            </h3>

            <ul className="mt-4 space-y-3 text-slate-600">
              <li>
                <a
                  href="#features"
                  className="hover:text-blue-600 transition"
                >
                  Features
                </a>
              </li>

              <li>
                <a
                  href="#how-it-works"
                  className="hover:text-blue-600 transition"
                >
                  How It Works
                </a>
              </li>

              <li>
                <a
                  href="#roadmap"
                  className="hover:text-blue-600 transition"
                >
                  Roadmap
                </a>
              </li>

              <li>
                <Link
                  href="/login"
                  className="hover:text-blue-600 transition"
                >
                  Login
                </Link>
              </li>
            </ul>
          </div>

          {/* Contact */}
          <div>
            <h3 className="font-semibold text-slate-900">
              Contact
            </h3>

            <ul className="mt-4 space-y-3 text-slate-600">
              <li>Hyderabad, India</li>

              <li>
                <a
                  href="mailto:contact@pricewise.ai"
                  className="hover:text-blue-600 transition"
                >
                  contact@pricewise.ai
                </a>
              </li>

              <li>
                <a
                  href="https://github.com"
                  target="_blank"
                  className="hover:text-blue-600 transition"
                >
                  GitHub
                </a>
              </li>

              <li>
                <a
                  href="https://linkedin.com"
                  target="_blank"
                  className="hover:text-blue-600 transition"
                >
                  LinkedIn
                </a>
              </li>
            </ul>
          </div>
        </div>

        {/* Bottom */}
        <div className="mt-12 flex flex-col items-center justify-between gap-4 border-t border-slate-200 pt-6 md:flex-row">
          <p className="text-sm text-slate-500">
            © {new Date().getFullYear()} PriceWise AI. All rights reserved.
          </p>

          <div className="flex gap-6 text-sm text-slate-500">
            <a
              href="#"
              className="hover:text-blue-600 transition"
            >
              Privacy Policy
            </a>

            <a
              href="#"
              className="hover:text-blue-600 transition"
            >
              Terms
            </a>

            <a
              href="#"
              className="hover:text-blue-600 transition"
            >
              Documentation
            </a>
          </div>
        </div>
      </div>
    </footer>
  );
}