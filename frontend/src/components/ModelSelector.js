export default function ModelSelector({ value, onChange, disabled = false }) {
  return (
    <select
      id="summary-model"
      className="max-w-xs rounded border border-gray-300 bg-white px-3 py-2 text-sm"
      value={value}
      onChange={onChange}
      disabled={disabled}
    >
      <option value="bart">BART</option>
      <option value="t5">T5</option>
    </select>
  );
}
