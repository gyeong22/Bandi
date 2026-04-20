/** 악보 생성 API 응답 (백엔드 스펙에 맞게 확장) */
export type SheetMusicGenerateResponse = {
  jobId: string;
  status: "queued" | "processing";
};
