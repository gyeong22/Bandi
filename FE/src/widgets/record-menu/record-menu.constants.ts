/** 레코드 메뉴 라벨 (회전 구간과 1:1 대응) */
export const RECORD_MENU_ITEMS = [
  "Producing Music Sheet",
  "Arranged for a band",
  "Performance feedback",
] as const;

export type RecordMenuItemLabel = (typeof RECORD_MENU_ITEMS)[number];
