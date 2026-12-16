"use client";
import { createClient } from "@supabase/supabase-js";

// FLAW 4: service-role key shipped to the browser bundle.
const url = process.env.NEXT_PUBLIC_SUPABASE_URL!;
const serviceRole = process.env.NEXT_PUBLIC_SUPABASE_SERVICE_ROLE_KEY!;
export const browserDb = createClient(url, serviceRole);
