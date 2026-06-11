export function ProgressBar({ value }) {
  const safeValue = Math.max(0, Math.min(100, value));
  return (
    <div className="progress-cell">
      <div className="progress-track">
        <span style={{ width: `${safeValue}%` }} />
      </div>
      <strong>{safeValue}%</strong>
    </div>
  );
}
