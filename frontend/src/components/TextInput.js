export default function TextInput({ value, onChange }) {
  return (
    <textarea
      className="w-full min-h-40 rounded border border-gray-300 p-3"
      placeholder="Enter text to summarize"
      value={value}
      onChange={onChange}
    />
  );
}
