import { useCallback, useEffect, useState } from 'react';
import { api, money } from '../../api';
import { useCart } from '../../context/CartContext';

const EMPTY_R = { name: '', description: '', cuisines: '', address: '', city: '', image: '🍽️', rating: 4, delivery_time_min: 30, cost_for_two: 400, is_open: true };
const EMPTY_M = { name: '', description: '', price: '', category: 'Mains', is_veg: true, is_available: true, image: '🍲' };

export default function AdminRestaurants() {
  const { notify } = useCart();
  const [restaurants, setRestaurants] = useState([]);
  const [selected, setSelected] = useState(null);
  const [menu, setMenu] = useState([]);
  const [rForm, setRForm] = useState(null); // null = closed, {..., id?}
  const [mForm, setMForm] = useState(null);

  const loadRestaurants = useCallback(() => api('/api/restaurants?limit=100').then(setRestaurants), []);
  const loadMenu = useCallback((id) => api(`/api/restaurants/${id}/menu`).then(setMenu), []);

  useEffect(() => { loadRestaurants(); }, [loadRestaurants]);
  useEffect(() => { if (selected) loadMenu(selected.id); }, [selected, loadMenu]);

  const saveRestaurant = async (e) => {
    e.preventDefault();
    const { id, ...rest } = rForm;
    const body = { ...rest, cuisines: rest.cuisines.split(',').map((s) => s.trim()).filter(Boolean), rating: +rest.rating, delivery_time_min: +rest.delivery_time_min, cost_for_two: +rest.cost_for_two };
    try {
      await api(id ? `/api/restaurants/${id}` : '/api/restaurants', { method: id ? 'PATCH' : 'POST', body });
      notify(id ? 'Restaurant updated' : 'Restaurant created');
      setRForm(null);
      loadRestaurants();
    } catch (err) { notify(err.message, 'error'); }
  };

  const toggleOpen = async (r) => {
    await api(`/api/restaurants/${r.id}`, { method: 'PATCH', body: { is_open: !r.is_open } });
    loadRestaurants();
  };

  const deleteRestaurant = async (r) => {
    if (!window.confirm(`Delete ${r.name} and its whole menu?`)) return;
    await api(`/api/restaurants/${r.id}`, { method: 'DELETE' });
    if (selected?.id === r.id) setSelected(null);
    loadRestaurants();
  };

  const saveItem = async (e) => {
    e.preventDefault();
    const { id, ...rest } = mForm;
    const body = { ...rest, price: +rest.price };
    try {
      await api(id ? `/api/menu/${id}` : `/api/restaurants/${selected.id}/menu`, { method: id ? 'PATCH' : 'POST', body });
      notify(id ? 'Item updated' : 'Item added');
      setMForm(null);
      loadMenu(selected.id);
    } catch (err) { notify(err.message, 'error'); }
  };

  const toggleAvail = async (m) => {
    await api(`/api/menu/${m.id}`, { method: 'PATCH', body: { is_available: !m.is_available } });
    loadMenu(selected.id);
  };

  const deleteItem = async (m) => {
    if (!window.confirm(`Delete ${m.name}?`)) return;
    await api(`/api/menu/${m.id}`, { method: 'DELETE' });
    loadMenu(selected.id);
  };

  const rf = (k) => (e) => setRForm({ ...rForm, [k]: e.target.type === 'checkbox' ? e.target.checked : e.target.value });
  const mf = (k) => (e) => setMForm({ ...mForm, [k]: e.target.type === 'checkbox' ? e.target.checked : e.target.value });

  return (
    <>
      <div className="row between">
        <h1>Restaurants & menus</h1>
        <button className="btn" onClick={() => setRForm({ ...EMPTY_R })}>+ New restaurant</button>
      </div>

      {rForm && (
        <form className="card pad form grid-form" onSubmit={saveRestaurant}>
          <h3 className="full">{rForm.id ? 'Edit restaurant' : 'New restaurant'}</h3>
          <label>Name<input required minLength={2} value={rForm.name} onChange={rf('name')} /></label>
          <label>Emoji / image<input value={rForm.image} onChange={rf('image')} /></label>
          <label className="full">Description<input value={rForm.description} onChange={rf('description')} /></label>
          <label>Cuisines (comma separated)<input value={rForm.cuisines} onChange={rf('cuisines')} /></label>
          <label>City<input required value={rForm.city} onChange={rf('city')} /></label>
          <label className="full">Address<input required minLength={3} value={rForm.address} onChange={rf('address')} /></label>
          <label>Rating<input type="number" step="0.1" min="0" max="5" value={rForm.rating} onChange={rf('rating')} /></label>
          <label>Delivery time (min)<input type="number" min="5" max="180" value={rForm.delivery_time_min} onChange={rf('delivery_time_min')} /></label>
          <label>Cost for two<input type="number" min="0" value={rForm.cost_for_two} onChange={rf('cost_for_two')} /></label>
          <label className="check"><input type="checkbox" checked={rForm.is_open} onChange={rf('is_open')} /> Open for orders</label>
          <div className="full row gap"><button className="btn">Save</button><button type="button" className="btn ghost" onClick={() => setRForm(null)}>Cancel</button></div>
        </form>
      )}

      <div className="admin-split">
        <div className="list">
          {restaurants.map((r) => (
            <div key={r.id} className={`card admin-r ${selected?.id === r.id ? 'selected' : ''}`} onClick={() => setSelected(r)}>
              <span className="thumb">{r.image}</span>
              <div className="grow">
                <strong>{r.name}</strong>
                <div className="muted small">{r.city} · {r.cuisines.join(', ')}</div>
              </div>
              <div className="row gap" onClick={(e) => e.stopPropagation()}>
                <button className={`btn sm ${r.is_open ? '' : 'ghost'}`} onClick={() => toggleOpen(r)}>{r.is_open ? 'Open' : 'Closed'}</button>
                <button className="btn sm ghost" onClick={() => setRForm({ ...r, cuisines: r.cuisines.join(', ') })}>Edit</button>
                <button className="btn sm ghost danger" onClick={() => deleteRestaurant(r)}>✕</button>
              </div>
            </div>
          ))}
        </div>

        <div className="card pad">
          {!selected ? (
            <p className="muted center">Select a restaurant to manage its menu.</p>
          ) : (
            <>
              <div className="row between">
                <h2>{selected.image} {selected.name} — menu</h2>
                <button className="btn sm" onClick={() => setMForm({ ...EMPTY_M })}>+ Add item</button>
              </div>
              {mForm && (
                <form className="form grid-form sub" onSubmit={saveItem}>
                  <label>Name<input required minLength={2} value={mForm.name} onChange={mf('name')} /></label>
                  <label>Price (₹)<input required type="number" step="0.01" min="1" value={mForm.price} onChange={mf('price')} /></label>
                  <label>Category<input required value={mForm.category} onChange={mf('category')} /></label>
                  <label>Emoji<input value={mForm.image} onChange={mf('image')} /></label>
                  <label className="full">Description<input value={mForm.description} onChange={mf('description')} /></label>
                  <label className="check"><input type="checkbox" checked={mForm.is_veg} onChange={mf('is_veg')} /> Vegetarian</label>
                  <label className="check"><input type="checkbox" checked={mForm.is_available} onChange={mf('is_available')} /> Available</label>
                  <div className="full row gap"><button className="btn sm">Save item</button><button type="button" className="btn sm ghost" onClick={() => setMForm(null)}>Cancel</button></div>
                </form>
              )}
              <table>
                <thead><tr><th>Item</th><th>Category</th><th>Price</th><th>Available</th><th /></tr></thead>
                <tbody>
                  {menu.map((m) => (
                    <tr key={m.id}>
                      <td><span className={`veg-mark ${m.is_veg ? 'veg' : 'nonveg'}`} /> {m.image} {m.name}</td>
                      <td>{m.category}</td>
                      <td>{money(m.price)}</td>
                      <td><input type="checkbox" checked={m.is_available} onChange={() => toggleAvail(m)} /></td>
                      <td className="actions">
                        <button className="btn sm ghost" onClick={() => setMForm({ ...m })}>Edit</button>
                        <button className="btn sm ghost danger" onClick={() => deleteItem(m)}>✕</button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </>
          )}
        </div>
      </div>
    </>
  );
}
