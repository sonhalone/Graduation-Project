import styles from './Loading.module.css'

export default function Loading({ message = 'Loading…', size = 'md' }) {
  return (
    <div className={`${styles.wrapper} ${styles[size]}`}>
      <div className={styles.spinner} />
      {message && <p className={styles.message}>{message}</p>}
    </div>
  )
}
