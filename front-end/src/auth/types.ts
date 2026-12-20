export type Me = {
  id: number;
  email: string;
  fullName: string;
  status: string;
  mssv: string | null;
  isStudent: boolean;
  canOrganize: boolean;
  canAdminister: boolean;
};

export type LoginResponse = {
  accessToken: string;
  tokenType: string;
  expiresAt: string;
  user: Me;
};
