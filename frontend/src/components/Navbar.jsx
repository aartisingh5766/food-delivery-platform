import { Link, NavLink, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { useCart } from '../context/CartContext';

export default function Navbar() {
  const { user, logout, isAdmin } = useAuth();
  const { cart } = useCart();
  const navigate = useNavigate();

  return (
    <header className="navbar">
      <div className="container nav-inner">
        <Link to={isAdmin ? '/admin' : '/'} className="brand">
          🍔 <span>FoodHub</span>
        </Link>
        <nav className="nav-links">
          {isAdmin ? (
            <>
              <NavLink to="/admin" end>Orders</NavLink>
              <NavLink to="/admin/restaurants">Restaurants</NavLink>
              <a href="/docs" target="_blank" rel="noreferrer">API Docs</a>
            </>
          ) : (
            <>
              <NavLink to="/" end>Restaurants</NavLink>
              {user && <NavLink to="/orders">My Orders</NavLink>}
              {user && (
                <NavLink to="/cart" className="cart-link">
                  🛒 Cart {cart.item_count > 0 && <span className="badge">{cart.item_count}</span>}
                </NavLink>
              )}
            </>
          )}
          {user ? (
            <div className="user-chip">
              <span title={user.email}>{user.name.split(' ')[0]}{isAdmin && ' (admin)'}</span>
              <button className="btn ghost sm" onClick={() => { logout(); navigate('/login'); }}>
                Logout
              </button>
            </div>
          ) : (
            <>
              <NavLink to="/login">Login</NavLink>
              <Link to="/register" className="btn sm">Sign up</Link>
            </>
          )}
        </nav>
      </div>
    </header>
  );
}
