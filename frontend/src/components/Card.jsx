export function Card({ children, className = "" }) {
  return (
    <div className={`stat-card ${className}`}>
      {children}
    </div>
  );
}