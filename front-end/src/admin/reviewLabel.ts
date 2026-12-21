const labels: Record<string, string> = {
  PendingReview: 'Pending review',
  InReview: 'In review',
  Approved: 'Approved',
  Rejected: 'Rejected',
  InitialSubmission: 'New event',
  PublishedRevision: 'Revision',
};
export const reviewLabel = (key: string) => labels[key] ?? key;
