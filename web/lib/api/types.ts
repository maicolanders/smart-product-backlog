export type ApiUser = {
  id: string;
  first_name: string;
  last_name: string;
  email: string;
  role: string;
};

export type ApiTokenResponse = {
  access_token: string;
  token_type: string;
  user: ApiUser;
};
