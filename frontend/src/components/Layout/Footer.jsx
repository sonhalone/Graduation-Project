import styles from './Footer.module.css'

export default function Footer() {
  return (
    <footer className={styles.footer}>
      <span>F1 Strategy Sim &copy; {new Date().getFullYear()}</span>
      <span className={styles.sep} />
      <span>Powered by FastF1 &amp; XGBoost</span>
    </footer>
  )
}
