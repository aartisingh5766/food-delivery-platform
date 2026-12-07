import { useState } from 'react';
import { Navigate, useNavigate } from 'react-router-dom';
import { api } from '../api';
import { useAuth } from '../context/AuthContext';
import { useCart } from '../context/CartContext';
import { BillSummary } from './Cart';

export default function Checkout() {
  const { user } = useAuth();
  const { cart, refresh } = useCart();
  const navigate = useNavigate();
  const [form, setForm] = useState({ delivery_address: '', phone: user?.phone || '', payment_method: 'cod', notes: '' });
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value });

  if (!cart.items.length && !busy) return <Navigate to="/cart" replace />;

  const placeOrder = async (e) => {
    e.preventDefault();
    setBusy(true);
    setError('');
    try {
      const order = await api('/api/orders', { method: 'POST', body: { ...form, notes: form.notes || null } });
      await refresh();
      navigate(`/orders/${order.id}`, { replace: true });
    } catch (err) {
      setError(err.message);
      setBusy(false);
    }
  };

  return (
    <div className="two-col">
      <section className="card pad">
        <h2>Delivery details</h2>
        {error && <div className="alert error">{error}</div>}
        <form id="checkout" onSubmit={placeOrder} className="form">
          <label>Delivery address<textarea required minLength={5} rows={3} value={form.delivery_address} onChange={set('delivery_address')} placeholder="Flat, street, area, city" /></label>
          <label>Phone<input required pattern="\+?[0-9]{7,15}" value={form.phone} onChange={set('phone')} placeholder="9876543210" /></label>
          <fieldset className="pay">
            <legend>Payment method</legend>
            {[['cod', '💵 Cash on delivery'], ['upi', '📱 UPI'], ['card', '💳 Card']].map(([v, l]) => (
              <label key={v} className={`pay-option ${form.payment_method === v ? 'on' : ''}`}>
                <input type="radio" name="pay" value={v} checked={form.payment_method === v} onChange={set('payment_method')} /> {l}
              </label>
            ))}
          </fieldset>
          <label>Notes for the restaurant (optional)<input value={form.notes} onChange={set('notes')} placeholder="Less spicy, no onions…" /></label>
        </form>
      </section>
      <aside className="card pad">
        <h3>{cart.restaurant_name}</h3>
        {cart.items.map((i) => (
          <div key={i.menu_item_id} className="row between small"><span>{i.quantity} × {i.name}</span><span>₹{i.line_total}</span></div>
        ))}
        <BillSummary cart={cart} />
        <button form="checkout" className="btn block" disabled={busy}>{busy ? 'Placing order…' : 'Place order'}</button>
      </aside>
    </div>
  );
}
