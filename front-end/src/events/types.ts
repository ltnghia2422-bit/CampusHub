export type Tag = { id: number; name: string };

export type MyParticipation = { status: string; cycleNo: number };

export type EventDetail = {
  id: number;
  ownerId: number;
  title: string;
  description: string;
  location: string;
  startsAt: string;
  endsAt: string;
  capacity: number;
  registeredCount: number;
  remainingSeats: number;
  cutoffAt: string;
  imageUrl: string | null;
  status: string;
  version: number;
  cancellationReason: string | null;
  cancelledAt: string | null;
  createdAt: string;
  tags: Tag[];
  myParticipation: MyParticipation | null;
  isFollowingOrganizer: boolean;
  allowedActions: string[];
};
