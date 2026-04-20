import styles from "./AudioPlayerBar.module.css";

type AudioPlayerBarProps = {
  title: string;
  durationLabel: string;
};

export function AudioPlayerBar({ title, durationLabel }: AudioPlayerBarProps) {
  return (
    <div className={styles.root}>
      <button type="button" aria-label="Play" className={styles.playButton}>
        <span className={styles.playIcon} />
      </button>
      <p className={styles.title}>{title}</p>
      <div className={styles.meta}>
        <div className={styles.track}>
          <div className={styles.trackFill} />
          <div className={styles.trackKnob} />
        </div>
        <span className={styles.duration}>{durationLabel}</span>
      </div>
    </div>
  );
}
