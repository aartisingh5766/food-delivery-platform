import { STATUS_LABEL, STATUS_STEPS } from '../api';

const ICON = { placed: '🧾', confirmed: '✅', preparing: '👨‍🍳', out_for_delivery: '🛵', delivered: '🏠' };

export default function StatusTracker({ order }) {
  if (order.status === 'cancelled') {
    return <div className="tracker cancelled">❌ This order was cancelled</div>;
  }
  const current = STATUS_STEPS.indexOf(order.status);
  const timeOf = (s) => order.status_history.find((h) => h.status === s)?.at;

  return (
    <ol className="tracker">
      {STATUS_STEPS.map((step, i) => {
        const t = timeOf(step);
        return (
          <li key={step} className={i < current ? 'done' : i === current ? 'active' : ''}>
            <span className="dot">{ICON[step]}</span>
            <span className="label">{STATUS_LABEL[step]}</span>
            {t && <span className="time">{new Date(t).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}</span>}
          </li>
        );
      })}
    </ol>
  );
}
