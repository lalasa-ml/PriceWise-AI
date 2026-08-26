interface CompetitorPrice {
  source_name: string;
  product_title: string;
  price: number;
  is_mock: boolean;
}

interface Props {
  analysis: {
    id: string;
    product_name: string;
    category: string;
    image_url?: string;
    recommended_price: number;
    price_floor: number;
    price_ceiling: number;
    market_position: string;
    confidence: string;
    rationale: string;
    competitor_prices: CompetitorPrice[];
    implied_margin_pct?: number;
    cost_price?: number;
  };
  onSave?: () => void;
  onNewAnalysis?: () => void;
  isSaved?: boolean;
}

const POSITION_STYLES: Record<string, string> = {
  budget: "bg-green-100 text-green-700",
  mid_market: "bg-blue-100 text-blue-700",
  premium: "bg-purple-100 text-purple-700",
};

const CONFIDENCE_STYLES: Record<string, string> = {
  low: "bg-red-100 text-red-700",
  medium: "bg-yellow-100 text-yellow-700",
  high: "bg-green-100 text-green-700",
};

export default function ResultCard({ analysis, onSave, onNewAnalysis, isSaved }: Props) {
  const posStyle = POSITION_STYLES[analysis.market_position] || "bg-gray-100 text-gray-700";
  const confStyle = CONFIDENCE_STYLES[analysis.confidence] || "bg-gray-100 text-gray-700";
  const minPrice = Math.min(...analysis.competitor_prices.map((c) => c.price));
  const maxPrice = Math.max(...analysis.competitor_prices.map((c) => c.price));
  const rangeWidth = maxPrice - minPrice || 1;

  return (
    <div className="space-y-6">
      {/* ── Recommendation Panel ── */}
      <div className="bg-white rounded-2xl border border-gray-200 p-6 shadow-sm">
        <div className="flex items-start justify-between gap-4">
          <div>
            <p className="text-sm text-gray-500 mb-1">AI Recommended Price</p>
            <p className="text-5xl font-bold text-gray-900">
              ₹{analysis.recommended_price?.toFixed(2)}
            </p>
            <p className="text-sm text-gray-500 mt-1">
              Range: ₹{analysis.price_floor?.toFixed(2)} — ₹
              {analysis.price_ceiling?.toFixed(2)}
            </p>
          </div>
          <div className="flex flex-col gap-2 items-end shrink-0">
            <span
              className={`text-xs font-medium px-2.5 py-1 rounded-full ${posStyle}`}
            >
              {analysis.market_position?.replace("_", "-")}
            </span>
            <span
              className={`text-xs font-medium px-2.5 py-1 rounded-full ${confStyle}`}
            >
              {analysis.confidence} confidence
            </span>
          </div>
        </div>

        {/* Rationale */}
        <p className="mt-4 text-sm text-gray-600 leading-relaxed">
          {analysis.rationale}
        </p>

        {/* Margin */}
        {analysis.implied_margin_pct && (
          <div className="mt-4 bg-brand-50 rounded-lg px-4 py-3">
            <p className="text-sm text-brand-700">
              💰 Implied margin at this price:{" "}
              <strong>{analysis.implied_margin_pct.toFixed(1)}%</strong>
            </p>
          </div>
        )}

        {/* Actions */}
        <div className="flex gap-3 mt-5">
          <button
            onClick={onSave}
            className={`flex-1 text-sm font-medium py-2 rounded-lg border transition-colors ${
              isSaved
                ? "bg-green-50 border-green-200 text-green-700"
                : "border-gray-300 text-gray-700 hover:border-brand-500 hover:text-brand-600"
            }`}
          >
            {isSaved ? "✓ Saved" : "Save Analysis"}
          </button>
          <button
            onClick={onNewAnalysis}
            className="flex-1 bg-brand-600 hover:bg-brand-700 text-white text-sm font-medium py-2 rounded-lg transition-colors"
          >
            + New Analysis
          </button>
        </div>
      </div>

      {/* ── Competitor Prices ── */}
      <div className="bg-white rounded-2xl border border-gray-200 p-6 shadow-sm">
        <div className="flex items-center justify-between mb-4">
          <h3 className="font-semibold text-gray-900">Competitor Prices</h3>
          {analysis.competitor_prices[0]?.is_mock && (
            <span className="text-xs text-gray-400 bg-gray-100 px-2 py-0.5 rounded-full">
              Sample market data
            </span>
          )}
        </div>

        <div className="space-y-3">
          {analysis.competitor_prices.map((c, i) => {
            const barPct = ((c.price - minPrice) / rangeWidth) * 100;
            return (
              <div key={i}>
                <div className="flex justify-between items-center text-sm mb-1">
                  <span className="text-gray-700 font-medium">{c.source_name}</span>
                  <span className="text-gray-900 font-semibold">
                    ₹{c.price.toFixed(2)}
                  </span>
                </div>
                <div className="h-1.5 bg-gray-100 rounded-full overflow-hidden">
                  <div
                    className="h-full bg-brand-400 rounded-full"
                    style={{ width: `${Math.max(barPct, 5)}%` }}
                  />
                </div>
                <p className="text-xs text-gray-400 mt-0.5">{c.product_title}</p>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}