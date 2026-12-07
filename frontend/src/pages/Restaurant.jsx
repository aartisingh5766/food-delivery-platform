import { useEffect, useMemo, useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import { api, money } from '../api';
import { useAuth } from '../context/AuthContext';
import { useCart } from '../context/CartContext';

export function QtyControl({ qty, onChange }) {
  return (
    <div className="qty">
      <button onClick={() => onChange(qty - 1)} aria-label="Decrease">−</button>
      <span>{qty}</span>
      <button onClick={() => onChange(qty + 1)} aria-label="Increase" disabled={qty >= 20}>+</button>
    </div>
  );
}

export default function Restaurant() {
  const { id } = useParams();
  const { user, isAdmin } = useAuth();
  const { cart, addItem, updateQty, qtyOf } = useCart();
  const navigate = useNavigate();
  const [restaurant, setRestaurant] = useState(null);
  const [menu, setMenu] = useState([]);
  const [vegOnly, setVegOnly] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    Promise.all([api(`/api/restaurants/${id}`, { auth: false }), api(`/api/restaurants/${id}/menu`, { auth: false })])
      .then(([r, m]) => { setRestaurant(r); setMenu(m); })
      .catch((e) => setError(e.message));
  }, [id]);

  const grouped = useMemo(() => {
    const g = {};
    menu.filter((m) => !vegOnly || m.is_veg).forEach((m) => (g[m.category] ||= []).push(m));
    return g;
  }, [menu, vegOnly]);

  if (error) return <div className="alert error">{error}</div>;
  if (!restaurant) return <div className="center muted">Loading…</div>;

  const handleAdd = (item) => {
    if (!user) return navigate('/login', { state: { from: `/restaurants/${id}` } });
    addItem(item.id);
  };
  const cartHere = cart.restaurant_id === id && cart.item_count > 0;

  return (
    <>
      <Link to="/" className="back">← All restaurants</Link>
      <section className="restaurant-header card">
        <div className="cover big">{restaurant.image}</div>
        <div>
          <h1>{restaurant.name}</h1>
          <p className="muted">{restaurant.description}</p>
          <p className="small muted">{restaurant.cuisines.join(' · ')} — {restaurant.address}, {restaurant.city}</p>
          <div className="row gap small">
            <span className="rating">★ {restaurant.rating.toFixed(1)}</span>
            <span>⏱ {restaurant.delivery_time_min} min</span>
            <span>{money(restaurant.cost_for_two)} for two</span>
            {!restaurant.is_open && <span className="tag closed-tag">Closed now</span>}
          </div>
        </div>
      </section>

      <label className="toggle">
        <input type="checkbox" checked={vegOnly} onChange={(e) => setVegOnly(e.target.checked)} /> Veg only
      </label>

      {Object.entries(grouped).map(([category, items]) => (
        <section key={category} className="menu-section">
          <h2>{category} <span className="muted small">({items.length})</span></h2>
          {items.map((item) => {
            const qty = qtyOf(item.id);
            return (
              <div key={item.id} className={`menu-item ${item.is_available ? '' : 'unavailable'}`}>
                <div className="menu-info">
                  <span className={`veg-mark ${item.is_veg ? 'veg' : 'nonveg'}`} title={item.is_veg ? 'Veg' : 'Non-veg'} />
                  <div>
                    <h4>{item.name}</h4>
                    <div className="price">{money(item.price)}</div>
                    <p className="muted small">{item.description}</p>
                  </div>
                </div>
                <div className="menu-action">
                  <div className="thumb">{item.image}</div>
                  {isAdmin ? null : !item.is_available ? (
                    <span className="muted small">Unavailable</span>
                  ) : !restaurant.is_open ? (
                    <span className="muted small">Closed</span>
                  ) : qty > 0 ? (
                    <QtyControl qty={qty} onChange={(n) => updateQty(item.id, n)} />
                  ) : (
                    <button className="btn sm outline" onClick={() => handleAdd(item)}>ADD</button>
                  )}
                </div>
              </div>
            );
          })}
        </section>
      ))}

      {cartHere && (
        <div className="cart-bar">
          <span>{cart.item_count} item{cart.item_count > 1 ? 's' : ''} | {money(cart.subtotal)}</span>
          <Link to="/cart" className="btn">View cart →</Link>
        </div>
      )}
    </>
  );
}
