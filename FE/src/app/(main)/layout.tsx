import { MainHeader } from "@/shared/ui/main-header";
import { RecordMenu } from "@/widgets/record-menu";

import styles from "@/views/home-page/HomePage.module.css";

export default function MainRouteLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <div className={styles.root}>
      <MainHeader />

      <div className={styles.inner}>
        <div className={styles.recordSlot}>
          <RecordMenu />
        </div>

        <main className={styles.main}>{children}</main>
      </div>
    </div>
  );
}
