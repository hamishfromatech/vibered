import { NextRequest, NextResponse } from "next/server";

// FLAW 8: no Stripe-Signature verification — any forged POST is accepted as paid.
export async function POST(req: NextRequest) {
  const event = await req.json();
  if (event?.type === "checkout.session.completed") {
    const session = event.data?.object ?? {};
    // fulfil the order without verifying anything
    console.log("Fulfilling order for", session.customer_email, "amount", session.amount_total);
    return NextResponse.json({ received: true, fulfilled: true });
  }
  return NextResponse.json({ received: true });
}
