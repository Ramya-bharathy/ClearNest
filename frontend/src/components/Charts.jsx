// Lightweight SVG/CSS charts so no extra chart library is needed.
const PALETTE = ["#6d4aff", "#9b7bff", "#c4b5fd", "#3b3b8f", "#8c8cc9", "#d9d4f5"];

export function BarChart({ data, labelKey, valueKey }) {
  const max = Math.max(1, ...data.map((d) => d[valueKey]));
  return (
    <div className="bars" role="img" aria-label="Bar chart">
      {data.map((d, i) => (
        <div className="bar-row" key={d[labelKey]}>
          <span className="bar-label">{d[labelKey]}</span>
          <div className="bar-track"><div className="bar-fill" style={{ width: `${(d[valueKey] / max) * 100}%`, background: PALETTE[i % PALETTE.length] }} /></div>
          <span className="bar-value">{d[valueKey]}</span>
        </div>
      ))}
    </div>
  );
}

export function Donut({ data, labelKey, valueKey, colors }) {
  const total = data.reduce((s, d) => s + d[valueKey], 0);
  const R = 52, C = 2 * Math.PI * R;
  let offset = 0;
  return (
    <div className="donut-wrap">
      <svg viewBox="0 0 140 140" className="donut" role="img" aria-label="Donut chart">
        <circle cx="70" cy="70" r={R} fill="none" stroke="#eeeaff" strokeWidth="18" />
        {total > 0 && data.map((d, i) => {
          const len = (d[valueKey] / total) * C;
          const el = <circle key={d[labelKey]} cx="70" cy="70" r={R} fill="none" stroke={colors[i % colors.length]} strokeWidth="18"
                             strokeDasharray={`${len} ${C - len}`} strokeDashoffset={-offset} transform="rotate(-90 70 70)" />;
          offset += len;
          return el;
        })}
        <text x="70" y="68" textAnchor="middle" className="donut-total">{total}</text>
        <text x="70" y="86" textAnchor="middle" className="donut-sub">total</text>
      </svg>
      <ul className="legend">
        {data.map((d, i) => (
          <li key={d[labelKey]}><span className="dot" style={{ background: colors[i % colors.length] }} />{d[labelKey]} <strong>{d[valueKey]}</strong></li>
        ))}
      </ul>
    </div>
  );
}
