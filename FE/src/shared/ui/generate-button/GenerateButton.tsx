import styles from "./GenerateButton.module.css";

type GenerateButtonProps = {
  label?: string;
  disabled?: boolean;
  onClick?: () => void;
};

export function GenerateButton({
  label = "생성 하기",
  disabled = false,
  onClick,
}: GenerateButtonProps) {
  return (
    <button
      type="button"
      disabled={disabled}
      onClick={onClick}
      className={styles.button}
    >
      {label}
    </button>
  );
}
