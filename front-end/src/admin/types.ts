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

export type EligibleStudent = { mssv: string; schoolEmail: string };

// The Events API answers in snake_case.
export type AdminTag = { id: number; name: string; created_at: string };

export type TagRequest = {
  id: number;
  proposer_id: number;
  proposed_name: string;
  status: string;
  submitted_at: string;
  decision_note: string | null;
};
