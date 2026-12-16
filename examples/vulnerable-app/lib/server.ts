import { createClient } from "@supabase/supabase-js";
// Server client — but it uses the service role everywhere, even for user requests.
export const supabase = createClient(
  process.env.NEXT_PUBLIC_SUPABASE_URL!,
  process.env.SUPABASE_SERVICE_ROLE_KEY!
);
