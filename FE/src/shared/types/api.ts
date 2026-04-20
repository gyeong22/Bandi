/** BTSS-FE `shared/types/api` 와 동일한 공통 API 오류 형태 */
export interface ApiError {
  message: string;
  code?: string;
  status?: number;
}

export interface ApiResponse<T> {
  data: T;
  message?: string;
}
