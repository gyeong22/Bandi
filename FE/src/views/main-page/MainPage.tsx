import Image from "next/image";

import styles from "./MainPage.module.css";

export function MainPage() {
  return (
    <div className={styles.root}>
      <div className={styles.recordWrapper}>
        <Image
          src="/record.png"
          alt="vinyl record"
          width={514}
          height={514}
          priority
          draggable={false}
          className={styles.record}
        />
      </div>
    </div>
  );
}
