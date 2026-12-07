import { useCallback, useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { api, money, STATUS_LABEL } from '../../api';
import { useCart } from '../../context/CartContext';
import useLiveSocket from '../../hooks/useLiveSocket';

const NEXT = {
  placed: ['confirmed', 'cancelled'],
  confirmed: ['preparing', 'cancelled'],
  preparing: ['out_for_delivery'],
  out_for_delivery: ['delivered'],
  delivered: [],
  cancelled: [],
};
const FILTERS = ['', 'placed', 'confirmed', 'preparing', 'out_for_delivery', 'delivered', 'cancelled'];

export default function AdminOrders() {
  const { notify } = useCart();
  const [orders, setOrders] = useState([]);
  const [stats, setStats] = useState(null);
  const [filter, setFilter] = useState('');
  const [busyId, setBusyId] = useState(null);

  const load = useCallback(() => {
    api(`/api/admin/orders${filter ? `?status=${filter}` : ''}`).then(setOrders).catch((e) => notify(e.message, 'error'));
    api('/api/admin/stats').then(setStats).catch(() => {});
  }, [filter, notify]);

  useEffect(() => { load(); }, [load]);

  // Live feed: new orders and status changes
  const live = useLiveSocket('/api/ws/admin', useCallback((msg) => {
    if (msg.event === 'order_created') notify(`New order from ${msg.order.customer_name} 🎉`);
    load();
  }, [load, notify]));

  const setStatus = async (id, status) => {
    setBusyId(id);
    try {
      await api(`/api/orders/${id}/status`, { method: 'PATCH', body: { status } });
      load();
    } catch (e) {
      notify(e.message, 'error');
    } finally {
      setBusyId(null);
    }
  };

  return (
    <>
      <div className="row between">
        <h1>Order dashboard</h1>
        <span className={`live ${live ? 'on' : ''}`}>{live ? '● Live feed' : '○ Connecting…'}</span>
      </div>

      {stats && (
        <div className="stats">
          <div className="card stat"><span>Total orders</span><strong>{stats.total_orders}</strong></div>
          <div className="card stat"><span>Revenue</span><strong>{money(stats.revenue)}</strong></div>
          <div className="card stat"><span>Active</span><strong>{['placed', 'confirmed', 'preparing', 'out_for_delivery'].reduce((s, k) => s + (stats.orders_by_status[k]?.count || 0), 0)}</strong></div>
          <div className="card stat"><span>Restaurants</span><strong>{stats.restaurants}</strong></div>
          <div className="card stat"><span>Customers</span><strong>{stats.customers}</strong></div>
        </div>
      )}

      <div className="chips">
        {FILTERS.map((f) => (
          <button key={f} className={`chip ${filter === f ? 'on' : ''}`} onClick={() => setFilter(f)}>
            {f ? STATUS_LABEL[f] : 'All'}
          </button>
        ))}
      </div>

      {orders.length === 0 ? (
        <div className="center muted">No orders here yet.</div>
      ) : (
        <div className="table-wrap card">
          <table>
            <thead>
              <tr><th>Order</th><th>Customer</th><th>Restaurant</th><th>Items</th><th>Total</th><th>Status</th><th>Actions</th></tr>
            </thead>
            <tbody>
              {orders.map((o) => (
                <tr key={o.id}>
                  <td><Link to={`/orders/${o.id}`}>#{o.id.slice(-6).toUpperCase()}</Link><br /><span className="muted small">{new Date(o.created_at).toLocaleTimeString()}</span></td>
                  <td>{o.customer_name}<br /><span className="muted small">{o.phone}</span></td>
                  <td>{o.restaurant_name}</td>
                  <td className="small">{o.items.map((i) => `${i.quantity}× ${i.name}`).join(', ')}</td>
                  <td>{money(o.total)}</td>
                  <td><span className={`status s-${o.status}`}>{STATUS_LABEL[o.status]}</span></td>
                  <td className="actions">
                    {NEXT[o.status].map((s) => (
                      <button key={s} disabled={busyId === o.id} className={`btn sm ${s === 'cancelled' ? 'ghost danger' : ''}`} onClick={() => setStatus(o.id, s)}>
                        {s === 'cancelled' ? 'Cancel' : `→ ${STATUS_LABEL[s]}`}
                      </button>
                    ))}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </>
  );
}
