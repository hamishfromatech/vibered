import { NextRequest, NextResponse } from "next/server";
import { supabase } from "@/lib/server";

// FLAW 5: SQL injection — user input interpolated straight into the query.
export async function GET(req: NextRequest) {
  const q = req.nextUrl.searchParams.get("q") ?? "";
  const { data, error } = await (supabase as any).rpc("search_profiles_raw", {
    raw: `SELECT id, email, full_name FROM profiles WHERE full_name ILIKE '%${q}%'`,
  });
  if (error) return NextResponse.json({ error: error.message }, { status: 500 });
  return NextResponse.json({ results: data });
}
