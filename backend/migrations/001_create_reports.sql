CREATE TABLE IF NOT EXISTS public.reports (
    id uuid PRIMARY KEY,
    user_id uuid NOT NULL REFERENCES auth.users (id) ON DELETE CASCADE,
    filename text NOT NULL,
    file_type text NOT NULL CHECK (file_type IN ('image/jpeg', 'image/png', 'application/pdf')),
    file_size bigint NOT NULL CHECK (file_size > 0),
    uploaded_at timestamptz NOT NULL,
    consent_version text NOT NULL DEFAULT 'privacy-v1',
    consented_at timestamptz NOT NULL DEFAULT now(),
    status text NOT NULL CHECK (status IN ('Pending', 'Processing', 'Analysed', 'Failed')),
    analysis jsonb,
    created_at timestamptz NOT NULL DEFAULT now(),
    CHECK ((status = 'Analysed') = (analysis IS NOT NULL))
);

ALTER TABLE public.reports
    ADD COLUMN IF NOT EXISTS consent_version text NOT NULL DEFAULT 'privacy-v1',
    ADD COLUMN IF NOT EXISTS consented_at timestamptz NOT NULL DEFAULT now();

CREATE INDEX IF NOT EXISTS reports_user_uploaded_at_idx
    ON public.reports (user_id, uploaded_at DESC);

ALTER TABLE public.reports ENABLE ROW LEVEL SECURITY;

DROP POLICY IF EXISTS "Users can read their own reports" ON public.reports;
CREATE POLICY "Users can read their own reports"
    ON public.reports FOR SELECT TO authenticated
    USING ((SELECT auth.uid()) = user_id);

DROP POLICY IF EXISTS "Users can insert their own reports" ON public.reports;
CREATE POLICY "Users can insert their own reports"
    ON public.reports FOR INSERT TO authenticated
    WITH CHECK ((SELECT auth.uid()) = user_id);

DROP POLICY IF EXISTS "Users can update their own reports" ON public.reports;
CREATE POLICY "Users can update their own reports"
    ON public.reports FOR UPDATE TO authenticated
    USING ((SELECT auth.uid()) = user_id)
    WITH CHECK ((SELECT auth.uid()) = user_id);

DROP POLICY IF EXISTS "Users can delete their own reports" ON public.reports;
CREATE POLICY "Users can delete their own reports"
    ON public.reports FOR DELETE TO authenticated
    USING ((SELECT auth.uid()) = user_id);
