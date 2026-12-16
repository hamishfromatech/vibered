"use client";
import { createClient } from "@supabase/supabase-js";

// FIX VR-004: browser client uses the anon key only; RLS enforces access.
const url = process.env.NEXT_PUBLIC_SUPABASE_URL!;
const anonKey = process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY!;
export const browserDb = createClient(url, anonKey);
