"use client";

import { useCallback, useState } from "react";

import { sheetMusicApi } from "@/features/sheet-music-generation/api/sheetMusicApi";
import { isHttpError } from "@/shared/lib/http/error";

type GenerationStatus = "idle" | "loading" | "success" | "error";

export function useSheetMusicGeneration() {
  const [audioFile, setAudioFile] = useState<File | null>(null);
  const [status, setStatus] = useState<GenerationStatus>("idle");
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  const pickFile = useCallback((file: File | null) => {
    setAudioFile(file);
    setErrorMessage(null);
    setStatus("idle");
  }, []);

  const generate = useCallback(async () => {
    if (!audioFile) {
      setErrorMessage("먼저 오디오 파일을 선택해 주세요.");
      setStatus("error");
      return;
    }

    setStatus("loading");
    setErrorMessage(null);

    try {
      await sheetMusicApi.postSheetMusicGenerate(audioFile);
      setStatus("success");
    } catch (e: unknown) {
      setStatus("error");
      if (isHttpError(e)) {
        setErrorMessage(e.message);
      } else if (e instanceof Error) {
        setErrorMessage(e.message);
      } else {
        setErrorMessage("요청에 실패했습니다.");
      }
    }
  }, [audioFile]);

  return {
    audioFile,
    pickFile,
    generate,
    status,
    errorMessage,
    isLoading: status === "loading",
  };
}
