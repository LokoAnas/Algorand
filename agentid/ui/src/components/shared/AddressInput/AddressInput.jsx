import { useState } from "react";
import { isValidAlgorandAddress, normalizeAddress } from "../../../utils/addressValidator";
import styles from "./AddressInput.module.scss";

export default function AddressInput({ onSubmit, placeholder = "Enter Algorand address..." }) {
  const [value, setValue] = useState("");
  const [error, setError] = useState("");

  function handleChange(e) {
    setValue(e.target.value);
    setError("");
  }

  function handleSubmit(e) {
    e.preventDefault();
    const addr = normalizeAddress(value);
    if (!isValidAlgorandAddress(addr)) {
      setError("Invalid Algorand address (must be 58 characters, A-Z2-7)");
      return;
    }
    onSubmit(addr);
  }

  return (
    <form className={styles.root} onSubmit={handleSubmit}>
      <input
        className={`${styles.input} ${error ? styles.invalid : ""}`}
        value={value}
        onChange={handleChange}
        placeholder={placeholder}
        spellCheck={false}
        autoComplete="off"
        maxLength={58}
      />
      <button className={styles.btn} type="submit">Look up</button>
      {error && <p className={styles.error}>{error}</p>}
    </form>
  );
}
