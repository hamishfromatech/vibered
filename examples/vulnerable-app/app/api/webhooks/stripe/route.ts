import { NextRequest, NextResponse } from "next/server";
import Stripe from "stripe";

// FIX VR-008: verify the Stripe signature against the raw body before any processing.
const stripe = new Stripe(process.env.STRIPE_SECRET_KEY!);
export async function POST(req: NextRequest) {
  const sig = req.headers.get("stripe-signature");
  if (!sig) return NextResponse.json({ error: "missing signature" }, { status: 400 });
  const rawBody = await req.text();
  let event: Stripe.Event;
  try {
    event = stripe.webhooks.constructEvent(rawBody, sig, process.env.STRIPE_WEBHOOK_SECRET!);
  } catch {
    return NextResponse.json({ error: "invalid signature" }, { status: 400 });
  }
  if (event.type === "checkout.session.completed") {
    const session = event.data.object as Stripe.Checkout.Session;
    console.log("Fulfilling order for", session.customer_email);
    // TODO: idempotent fulfilment keyed on event.id
  }
  return NextResponse.json({ received: true });
}
