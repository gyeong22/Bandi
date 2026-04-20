import styles from "./UploadSection.module.css";

type UploadSectionProps = {
  instruction: string;
  onFileChange?: (file: File | null) => void;
};

function SpeakerIcon() {
  return (
    <svg
      xmlns="http://www.w3.org/2000/svg"
      viewBox="0 0 24 24"
      fill="currentColor"
      className={styles.speakerIcon}
      aria-hidden
    >
      <path d="M13.5 4.06c0-1.336-1.616-2.005-2.56-1.06l-4.5 4.5H4.75A1.75 1.75 0 003 9.25v5.5c0 .966.784 1.75 1.75 1.75h2.19l4.5 4.5c.945.945 2.561.276 2.561-1.06V4.06zM15.28 9.22a.75.75 0 10-1.06 1.06 3.5 3.5 0 010 4.95.75.75 0 101.06 1.06 5 5 0 000-7.07zm2.12-2.12a.75.75 0 10-1.06 1.06 7 7 0 010 9.9.75.75 0 101.06-1.06 5.5 5.5 0 000-7.78z" />
    </svg>
  );
}

export function UploadSection({ instruction, onFileChange }: UploadSectionProps) {
  return (
    <div className={styles.root}>
      <p className={styles.instruction}>{instruction}</p>
      <label className={styles.dropzone}>
        <input
          type="file"
          accept=".mp3,.wav,audio/mpeg,audio/wav"
          className={styles.fileInput}
          onChange={(e) => {
            const file = e.target.files?.[0] ?? null;
            onFileChange?.(file);
          }}
        />
        <SpeakerIcon />
        <span className={styles.hint}>Upload a .mp3 or .wav</span>
      </label>
    </div>
  );
}
