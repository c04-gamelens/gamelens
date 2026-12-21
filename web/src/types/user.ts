export interface User {
  id: string;
  email: string;
  nickname: string;
  bio: string | null;
  avatar_url: string | null;
  role: "user" | "admin";
}
