export default function TextInput({ value, onChange, disabled = false }) {
  return (
    <textarea
      className="form-control min-h-48"
      placeholder="Enter text to summarize"
      value={value}
      onChange={onChange}
      disabled={disabled}
    />
  );
}
