import Link from "next/link";

import styles from "./MainHeader.module.css";

export function MainHeader() {
  return (
    <header className={styles.header}>
      <Link href="/login" className={styles.link}>
        LOGIN
      </Link>
    </header>
  );
}
