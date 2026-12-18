export interface IgdbNamed {
  id: number;
  name: string;
}

export interface IgdbCover {
  id: number;
  url: string; // es. "//images.igdb.com/igdb/image/upload/t_thumb/co1abc.jpg"
}

export interface Game {
  id: number;
  name: string;
  summary?: string;
  rating?: number; // 0-100
  first_release_date?: number; // unix timestamp (secondi)
  cover?: IgdbCover;
  genres?: IgdbNamed[];
  platforms?: IgdbNamed[];
}
