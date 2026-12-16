import { NextRequest, NextResponse } from "next/server";
import { supabase } from "@/lib/server";

// FLAW 2: IDOR — returns any user's profile with no ownership check.
export async function GET(_req: NextRequest, { params }: { params: { id: string } }) {
  const { data, error } = await supabase
    .from("profiles")
    .select("id, email, full_name, role")
    .eq("id", params.id)
    .single();
  if (error) return NextResponse.json({ error: error.message }, { status: 404 });
  return NextResponse.json(data);
}
