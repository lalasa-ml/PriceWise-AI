-- Creates the analyses table (one row per pricing analysis)

CREATE TABLE public.analyses (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id             UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    product_name        TEXT NOT NULL,
    category            TEXT NOT NULL,
    description         TEXT,
    image_url           TEXT,
    cost_price          NUMERIC(10, 2),
    recommended_price   NUMERIC(10, 2),
    price_floor         NUMERIC(10, 2),
    price_ceiling       NUMERIC(10, 2),
    market_position     TEXT CHECK (market_position IN ('budget', 'mid_market', 'premium')),
    confidence          TEXT CHECK (confidence IN ('low', 'medium', 'high')),
    rationale           TEXT,
    competitor_prices   JSONB,
    status              TEXT NOT NULL DEFAULT 'completed'
                            CHECK (status IN ('pending', 'processing', 'completed', 'failed')),
    is_saved            BOOLEAN NOT NULL DEFAULT FALSE,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_analyses_user_id      ON public.analyses(user_id);
CREATE INDEX idx_analyses_user_created ON public.analyses(user_id, created_at DESC);

-- Row Level Security
ALTER TABLE public.analyses ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Users can manage own analyses"
    ON public.analyses FOR ALL
    USING (auth.uid() = user_id);