import { cookies } from "next/headers";
import { NextResponse } from "next/server";
import { createRouteHandlerClient } from "@supabase/auth-helpers-nextjs";

import type { Database } from "@/lib/database.types";

export async function GET() {
  const supabase = createRouteHandlerClient<Database>({ cookies });
  const {
    data: { user },
  } = await supabase.auth.getUser();

  if (!user) {
    return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
  }

  const { data, error } = await supabase
    .from("predictions")
    .select("id, created_at, predicted_direction, start_price, is_correct")
    .eq("user_id", user.id)
    .order("created_at", { ascending: false })
    .limit(100);

  if (error) {
    return NextResponse.json({ error: error.message }, { status: 500 });
  }

  const total = data?.length ?? 0;
  const correct = data?.filter((row) => row.is_correct)?.length ?? 0;
  const winRate = total ? correct / total : 0;

  return NextResponse.json({
    predictions: data ?? [],
    total_predictions: total,
    correct_predictions: correct,
    win_rate: winRate,
  });
}
