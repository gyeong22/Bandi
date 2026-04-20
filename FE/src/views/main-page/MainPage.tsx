import Image from "next/image";
import { Nanum_Myeongjo } from "next/font/google";

import { MAIN_PAGE_COPY } from "./main-page.constants";
import styles from "./MainPage.module.css";

const nanumMyeongjo = Nanum_Myeongjo({
  weight: ["400"],
  subsets: ["latin"],
});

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
      <p className={`${styles.subtitle} ${nanumMyeongjo.className}`}>
        {MAIN_PAGE_COPY.subtitle}
      </p>
      <Image
        src="/logo.png"
        alt="Bandi logo"
        width={500}
        height={160}
        className={styles.logo}
      />
    </div>
  );
}
