export type Tag = { id: number; name: string };

export type MyParticipation = { status: string; cycle_no: number };

export type EventDetail = {
  id: number;
  owner_id: number;
  title: string;
  description: string;
  location: string;
  starts_at: string;
  ends_at: string;
  capacity: number;
  registered_count: number;
  remaining_seats: number;
  cutoff_at: string;
  image_url: string | null;
  status: string;
  version: number;
  cancellation_reason: string | null;
  cancelled_at: string | null;
  created_at: string;
  tags: Tag[];
  my_participation: MyParticipation | null;
  is_following_organizer: boolean;
  allowed_actions: string[];
};
