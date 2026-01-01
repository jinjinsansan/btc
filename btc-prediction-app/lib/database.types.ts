export type Json = string | number | boolean | null | { [key: string]: Json | undefined } | Json[];

export interface Database {
  public: {
    Tables: {
      predictions: {
        Row: {
          id: number;
          user_id: string;
          created_at: string | null;
          predicted_direction: string | null;
          start_price: number | null;
          end_price: number | null;
          start_time: string | null;
          end_time: string | null;
          actual_direction: string | null;
          is_correct: boolean | null;
        };
        Insert: {
          id?: number;
          user_id: string;
          created_at?: string | null;
          predicted_direction?: string | null;
          start_price?: number | null;
          end_price?: number | null;
          start_time?: string | null;
          end_time?: string | null;
          actual_direction?: string | null;
          is_correct?: boolean | null;
        };
        Update: Partial<Database["public"]["Tables"]["predictions"]["Insert"]>;
      };
      profiles: {
        Row: {
          id: string;
          updated_at: string | null;
          username: string | null;
          subscription_plan: string | null;
          stripe_customer_id: string | null;
        };
        Insert: {
          id: string;
          updated_at?: string | null;
          username?: string | null;
          subscription_plan?: string | null;
          stripe_customer_id?: string | null;
        };
        Update: Partial<Database["public"]["Tables"]["profiles"]["Insert"]>;
      };
    };
  };
}
