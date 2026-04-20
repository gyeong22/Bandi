import type { ApiError } from "@/shared/types/api";

export class HttpError extends Error {
  constructor(
    message: string,
    public readonly status: number,
    public readonly code?: string,
    public readonly body?: ApiError,
  ) {
    super(message);
    this.name = "HttpError";
    Object.setPrototypeOf(this, HttpError.prototype);
  }
}

export function isHttpError(e: unknown): e is HttpError {
  return e instanceof HttpError;
}
