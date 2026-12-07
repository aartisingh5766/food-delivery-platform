import { Link } from 'react-router-dom';
import { money } from '../api';
import { useCart } from '../context/CartContext';
import { QtyControl } from './Restaurant';

export function BillSummary({ cart }) {
  return (
    <div className="bill">
      <div className="row between"><span>Item total</span><span>{money(cart.subtotal)}</span></div>
      <div className="row between"><span>Delivery fee</span><span>{cart.delivery_fee ? money(cart.delivery_fee) : 'FREE'}</span></div>
      <div className="row between"><span>Taxes (5%)</span><span>{money(cart.tax)}</span></div>
      <div className="row between total"><span>To pay</span><span>{money(cart.total)}</span></div>
    </div>
  );
}

export default function Cart() {
  const { cart, updateQty, clear } = useCart();

  if (!cart.items.length) {
    return (
      <div className="empty card">
        <div className="big-emoji">🛒</div>
        <h2>Your cart is empty</h2>
        <p className="muted">Find something delicious to eat.</p>
        <Link to="/" className="btn">Browse restaurants</Link>
      </div>
    );
  }

  return (
    <div className="two-col">
      <section className="card pad">
        <div className="row between">
          <h2>Your order from <Link to={`/restaurants/${cart.restaurant_id}`}>{cart.restaurant_name}</Link></h2>
          <button className="btn ghost sm" onClick={clear}>Clear cart</button>
        </div>
        {cart.items.map((i) => (
          <div key={i.menu_item_id} className="cart-line">
            <span className={`veg-mark ${i.is_veg ? 'veg' : 'nonveg'}`} />
            <span className="grow">{i.name}<br /><span className="muted small">{money(i.price)} each</span></span>
            <QtyControl qty={i.quantity} onChange={(n) => updateQty(i.menu_item_id, n)} />
            <span className="line-total">{money(i.line_total)}</span>
          </div>
        ))}
        {cart.subtotal < 500 && <p className="small muted">Add {money(500 - cart.subtotal)} more for free delivery.</p>}
      </section>
      <aside className="card pad">
        <h3>Bill details</h3>
        <BillSummary cart={cart} />
        <Link to="/checkout" className="btn block">Proceed to checkout</Link>
      </aside>
    </div>
  );
}
