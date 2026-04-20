import styles from "./CategoryPlaceholder.module.css";

export type CategoryPlaceholderProps = {
  title: string;
};

export function CategoryPlaceholder({ title }: CategoryPlaceholderProps) {
  return (
    <div className={styles.root}>
      <p className={styles.title}>{title}</p>
    </div>
  );
}
