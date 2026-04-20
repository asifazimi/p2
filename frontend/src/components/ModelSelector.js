export default function ModelSelector({ value, onChange, disabled = false }) {
  return (
    <select
      id="summary-model"
      className="form-control"
      value={value}
      onChange={onChange}
      disabled={disabled}
    >
      <option value="bart">BART</option>
      <option value="t5">T5</option>
    </select>
  );
}
