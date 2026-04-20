import Link from "next/link";

import styles from "./LoginPage.module.css";

export default function LoginPage() {
  return (
    <div className={styles.root}>
      <h1 className={styles.title}>Login</h1>
      <p className={styles.description}>
        로그인 UI는 추후 연동합니다.
      </p>
      <Link href="/" className={styles.homeLink}>
        메인으로
      </Link>
    </div>
  );
}
