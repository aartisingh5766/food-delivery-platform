import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { api, money, STATUS_LABEL } from '../api';

export default function Orders() {
  const [orders, setOrders] = useState(null);
  const [error, setError] = useState('');

  useEffect(() => {
    api('/api/orders').then(setOrders).catch((e) => setError(e.message));
  }, []);

  if (error) return <div className="alert error">{error}</div>;
  if (!orders) return <div className="center muted">Loading orders…</div>;
  if (!orders.length) {
    return (
      <div className="empty card">
        <div className="big-emoji">🧾</div>
        <h2>No orders yet</h2>
        <Link to="/" className="btn">Order something</Link>
      </div>
    );
  }

  return (
    <>
      <h1>My orders</h1>
      <div className="list">
        {orders.map((o) => (
          <Link to={`/orders/${o.id}`} key={o.id} className="card order-row">
            <div>
              <h3>{o.restaurant_name}</h3>
              <p className="muted small">
                #{o.id.slice(-6).toUpperCase()} · {new Date(o.created_at).toLocaleString()} ·{' '}
                {o.items.map((i) => `${i.quantity}× ${i.name}`).join(', ')}
              </p>
            </div>
            <div className="right">
              <span className={`status s-${o.status}`}>{STATUS_LABEL[o.status]}</span>
              <div className="price">{money(o.total)}</div>
            </div>
          </Link>
        ))}
      </div>
    </>
  );
}
