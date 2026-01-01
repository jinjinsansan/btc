import { cookies } from "next/headers";
import { NextResponse } from "next/server";
import { createRouteHandlerClient } from "@supabase/auth-helpers-nextjs";

import type { Database } from "@/lib/database.types";

const ENGINE_URL = process.env.PREDICTION_ENGINE_URL ?? "http://localhost:8000";

export async function POST() {
  const supabase = createRouteHandlerClient<Database>({ cookies });
  const {
    data: { user },
  } = await supabase.auth.getUser();

  if (!user) {
    return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
  }

  const engineResponse = await fetch(`${ENGINE_URL}/predict`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ symbol: "BTC-USDT" }),
    cache: "no-store",
  });

  if (!engineResponse.ok) {
    const errorText = await engineResponse.text();
    return NextResponse.json({ error: "Engine failure", detail: errorText }, { status: 502 });
  }

  const predictionPayload = await engineResponse.json();

  const { error: insertError } = await supabase.from("predictions").insert({
    user_id: user.id,
    predicted_direction: predictionPayload.prediction,
    start_price: predictionPayload.snapshot?.current_price ?? null,
    start_time: predictionPayload.generated_at,
  });

  if (insertError) {
    return NextResponse.json({ error: insertError.message }, { status: 500 });
  }

  return NextResponse.json(predictionPayload);
}
