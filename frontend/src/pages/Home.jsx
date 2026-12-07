import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { api, money } from '../api';

export default function Home() {
  const [restaurants, setRestaurants] = useState([]);
  const [cuisines, setCuisines] = useState([]);
  const [q, setQ] = useState('');
  const [cuisine, setCuisine] = useState('');
  const [sort, setSort] = useState('rating');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    api('/api/restaurants/cuisines', { auth: false }).then(setCuisines).catch(() => {});
  }, []);

  useEffect(() => {
    const params = new URLSearchParams({ sort });
    if (q.trim()) params.set('q', q.trim());
    if (cuisine) params.set('cuisine', cuisine);
    setLoading(true);
    const t = setTimeout(() => {
      api(`/api/restaurants?${params}`, { auth: false })
        .then((r) => { setRestaurants(r); setError(''); })
        .catch((e) => setError(e.message))
        .finally(() => setLoading(false));
    }, 250);
    return () => clearTimeout(t);
  }, [q, cuisine, sort]);

  return (
    <>
      <section className="hero">
        <h1>Hungry? Order from the best places near you.</h1>
        <p>Fresh food, fast delivery, live order tracking.</p>
        <input
          className="search"
          placeholder="Search restaurants or cuisines — try “pizza”, “biryani”…"
          value={q}
          onChange={(e) => setQ(e.target.value)}
        />
      </section>

      <div className="filters">
        <div className="chips">
          <button className={`chip ${!cuisine ? 'on' : ''}`} onClick={() => setCuisine('')}>All</button>
          {cuisines.map((c) => (
            <button key={c} className={`chip ${cuisine === c ? 'on' : ''}`} onClick={() => setCuisine(c)}>{c}</button>
          ))}
        </div>
        <select value={sort} onChange={(e) => setSort(e.target.value)}>
          <option value="rating">Top rated</option>
          <option value="delivery_time">Fastest delivery</option>
          <option value="cost">Cost: low to high</option>
        </select>
      </div>

      {error && <div className="alert error">{error}</div>}
      {loading ? (
        <div className="center muted">Loading restaurants…</div>
      ) : restaurants.length === 0 ? (
        <div className="center muted">No restaurants match your search.</div>
      ) : (
        <div className="grid">
          {restaurants.map((r) => (
            <Link key={r.id} to={`/restaurants/${r.id}`} className={`card restaurant-card ${r.is_open ? '' : 'closed'}`}>
              <div className="cover">{r.image}</div>
              <div className="card-body">
                <div className="row between">
                  <h3>{r.name}</h3>
                  <span className="rating">★ {r.rating.toFixed(1)}</span>
                </div>
                <p className="muted small">{r.cuisines.join(' · ')}</p>
                <div className="row between small muted">
                  <span>⏱ {r.delivery_time_min} min</span>
                  <span>{money(r.cost_for_two)} for two</span>
                  <span>📍 {r.city}</span>
                </div>
                {!r.is_open && <span className="tag closed-tag">Currently closed</span>}
              </div>
            </Link>
          ))}
        </div>
      )}
    </>
  );
}
