import { http } from "@/shared/lib/http/client";

import type { SheetMusicGenerateResponse } from "./sheetMusicApi.types";

const routes = {
  generate: "/api/sheet-music/generate",
} as const;

export function postSheetMusicGenerate(
  file: File,
): Promise<SheetMusicGenerateResponse> {
  const body = new FormData();
  body.append("file", file);
  return http.postFormData<SheetMusicGenerateResponse>(routes.generate, body);
}

export const sheetMusicApi = {
  postSheetMusicGenerate,
};
