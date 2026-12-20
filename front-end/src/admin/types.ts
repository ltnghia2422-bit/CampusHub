import type { Me } from '../auth/types';

export type Page<T> = {
  items: T[];
  page: number;
  pageSize: number;
  total: number;
};

export type OrganizerRequest = {
  id: number;
  status: string;
  note: string | null;
  submittedAt: string;
  decisionNote: string | null;
  decidedAt: string | null;
  applicant: Me;
  decidedBy: { id: number; fullName: string } | null;
};
