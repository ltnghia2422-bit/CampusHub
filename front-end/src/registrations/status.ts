export const STATUS_TEXT: Record<string, string> = {
  PendingConfirmation: 'Pending. This request does not hold a seat yet.',
  Registered: 'You are registered.',
  RejectedFull: 'Your request was rejected because the event was full.',
  CancelledByUser: 'You cancelled your registration.',
  CancelledByOrganizer: 'The organizer cancelled your registration.',
};

export type Outcome = {
  eventId: number;
  cycleNo: number;
  status: string;
  requestedAt: string;
  changedAt: string;
  remainingSeats: number;
};

export type RegistrationAction = 'register' | 'cancel' | 'withdraw_pending';

export type ResultState = { action: RegistrationAction; outcome: Outcome };
