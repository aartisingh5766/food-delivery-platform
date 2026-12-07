import { useCallback, useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { api, money, STATUS_LABEL } from '../api';
import StatusTracker from '../components/StatusTracker';
import { useAuth } from '../context/AuthContext';
import useLiveSocket from '../hooks/useLiveSocket';

export default function OrderDetail() {
  const { id } = useParams();
  const { isAdmin } = useAuth();
  const [order, setOrder] = useState(null);
  const [error, setError] = useState('');
  const [flash, setFlash] = useState(false);

  useEffect(() => {
    api(`/api/orders/${id}`).then(setOrder).catch((e) => setError(e.message));
  }, [id]);

  // Real-time status updates over WebSocket
  const onMessage = useCallback((msg) => {
    if (!msg.order) return;
    setOrder((prev) => {
      if (prev && prev.status !== msg.order.status) {
        setFlash(true);
        setTimeout(() => setFlash(false), 1500);
      }
      return msg.order;
    });
  }, []);
  const live = useLiveSocket(order ? `/api/ws/orders/${id}` : null, onMessage);

  const cancel = async () => {
    if (!window.confirm('Cancel this order?')) return;
    try {
      setOrder(await api(`/api/orders/${id}/cancel`, { method: 'POST' }));
    } catch (e) {
      setError(e.message);
    }
  };

  if (error && !order) return <div className="alert error">{error}</div>;
  if (!order) return <div className="center muted">Loading order…</div>;

  return (
    <>
      <Link to={isAdmin ? '/admin' : '/orders'} className="back">← {isAdmin ? 'All orders' : 'My orders'}</Link>
      <div className="two-col">
        <section className={`card pad ${flash ? 'flash' : ''}`}>
          <div className="row between">
            <h2>Order #{order.id.slice(-6).toUpperCase()}</h2>
            <span className={`live ${live ? 'on' : ''}`}>{live ? '● Live' : '○ Connecting…'}</span>
          </div>
          <p className="muted small">{order.restaurant_name} · placed {new Date(order.created_at).toLocaleString()}</p>
          <h3 className={`status-big s-${order.status}`}>{STATUS_LABEL[order.status]}</h3>
          <StatusTracker order={order} />
          {error && <div className="alert error">{error}</div>}
          {!isAdmin && order.status === 'placed' && (
            <button className="btn ghost danger" onClick={cancel}>Cancel order</button>
          )}
        </section>
        <aside className="card pad">
          <h3>Items</h3>
          {order.items.map((i) => (
            <div key={i.menu_item_id} className="row between small"><span>{i.quantity} × {i.name}</span><span>{money(i.line_total)}</span></div>
          ))}
          <div className="bill">
            <div className="row between"><span>Item total</span><span>{money(order.subtotal)}</span></div>
            <div className="row between"><span>Delivery</span><span>{order.delivery_fee ? money(order.delivery_fee) : 'FREE'}</span></div>
            <div className="row between"><span>Taxes</span><span>{money(order.tax)}</span></div>
            <div className="row between total"><span>Paid ({order.payment_method.toUpperCase()})</span><span>{money(order.total)}</span></div>
          </div>
          <h3>Delivery to</h3>
          <p className="small">{order.delivery_address}<br />📞 {order.phone}</p>
          {order.notes && <p className="small muted">Note: {order.notes}</p>}
        </aside>
      </div>
    </>
  );
}
