import { MainHeader } from "@/shared/ui/main-header";
import { HomeWorkspace } from "@/widgets/home-workspace";
import { RecordMenu } from "@/widgets/record-menu";

import { HOME_PAGE_COPY } from "./home-page.constants";
import styles from "./HomePage.module.css";

export function HomePage() {
  return (
    <div className={styles.root}>
      <MainHeader />

      <div className={styles.inner}>
        <div className={styles.recordSlot}>
          <RecordMenu />
        </div>

        <main className={styles.main}>
          <HomeWorkspace {...HOME_PAGE_COPY} />
        </main>
      </div>
    </div>
  );
}
